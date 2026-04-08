from flask import Flask, render_template, request, redirect, session
import sqlite3, os, base64
import cv2
import numpy as np
import face_recognition

app = Flask(__name__)
app.secret_key = "secret123"

# IMAGE SIZE LIMIT FIX
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# FOLDER
os.makedirs("static/faces", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# DATABASE
conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
    name TEXT,
    encoding BLOB
)
""")
conn.commit()

# ---------- FUNCTIONS ---------- #
def decode(img):
    try:
        img = img.split(",")[1]
        img = base64.b64decode(img)
        nparr = np.frombuffer(img, np.uint8)
        return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    except:
        return None

def encoding(img):
    if img is None:
        return None
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    faces = face_recognition.face_locations(rgb)
    if len(faces) == 0:
        return None
    return face_recognition.face_encodings(rgb, faces)[0]

def is_live(img1, img2):
    if img1 is None or img2 is None:
        return False
    diff = cv2.absdiff(img1, img2)
    return np.mean(diff) > 5

# ---------- ROUTES ---------- #

@app.route("/")
def home():
    return render_template("index.html")

# ✅ REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["username"]
        img = decode(request.form["image"])
        enc = encoding(img)

        if enc is None:
            return "Face not detected ❌"

        c.execute("INSERT INTO users VALUES (?,?)", (name, enc.tobytes()))
        conn.commit()

        cv2.imwrite(f"static/faces/{name}.jpg", img)

        return redirect("/login")

    return render_template("register.html")

# ✅ LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["username"]
        img1 = decode(request.form["image"])

        c.execute("SELECT encoding FROM users WHERE name=?", (name,))
        data = c.fetchone()

        if not data:
            return "User not found ❌"

        stored = np.frombuffer(data[0])
        enc = encoding(img1)

        if enc is None:
            return "Face not detected ❌"

        if face_recognition.compare_faces([stored], enc)[0]:
            session["user"] = name
            return redirect("/dashboard")

        return "Face not match ❌"

    return render_template("login.html")

# ✅ DASHBOARD
@app.route("/dashboard")
def dashboard():
    c.execute("SELECT name FROM users")
    data = c.fetchall()

    users = []
    active = 0

    for u in data:
        name = u[0]

        if os.path.exists(f"static/faces/{name}.jpg"):
            status = "Active"
            active += 1
        else:
            status = "Inactive"

        users.append({"name": name, "status": status})

    return render_template(
        "dashboard.html",
        users=users,
        total=len(users),
        active=active,
        inactive=len(users) - active
    )

# ✅ DELETE USER
@app.route("/delete/<name>")
def delete(name):
    c.execute("DELETE FROM users WHERE name=?", (name,))
    conn.commit()

    path = f"static/faces/{name}.jpg"
    if os.path.exists(path):
        os.remove(path)

    return redirect("/dashboard")

# ✅ PROFILE PAGE (🔥 FIXED - IMPORTANT)
@app.route("/profile/<name>")
def profile(name):

    # LOAD FILES
    files = []
    if os.path.exists("uploads"):
        for f in os.listdir("uploads"):
            if f.startswith(name):
                files.append(f)

    # LOAD PROFILE DATA
    conn.execute("""
    CREATE TABLE IF NOT EXISTS profile(
        name TEXT,
        phone TEXT,
        email TEXT
    )
    """)

    data = conn.execute(
        "SELECT phone, email FROM profile WHERE name=?",
        (name,)
    ).fetchone()

    phone = data[0] if data else ""
    email = data[1] if data else ""

    return render_template(
        "profile.html",
        name=name,
        docs=files,
        phone=phone,
        email=email
    )

# ✅ UPDATE PROFILE
@app.route("/update_profile/<name>", methods=["POST"])
def update_profile(name):
    phone = request.form.get("phone")
    email = request.form.get("email")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS profile(
        name TEXT,
        phone TEXT,
        email TEXT
    )
    """)

    conn.execute("DELETE FROM profile WHERE name=?", (name,))
    conn.execute("INSERT INTO profile VALUES (?,?,?)", (name, phone, email))
    conn.commit()

    return redirect(f"/profile/{name}")

# ✅ FILE UPLOAD
@app.route("/upload/<name>", methods=["POST"])
def upload(name):

    if "file" not in request.files:
        return "No file ❌"

    file = request.files["file"]

    if file.filename == "":
        return "No selected file ❌"

    doc_type = request.form["doc_type"]

    filename = f"{name}_{doc_type}_{file.filename}"
    path = os.path.join("uploads", filename)

    file.save(path)

    return redirect(f"/profile/{name}")

# ---------- RUN ---------- #
if __name__ == "__main__":
    app.run(debug=True)

# ✅ VIEW DOCUMENT
@app.route("/view/<filename>")
def view_file(filename):
    return redirect(f"/uploads/{filename}")

# ✅ DELETE DOCUMENT
@app.route("/delete_file/<filename>/<name>")
def delete_file(filename, name):
    path = os.path.join("uploads", filename)

    if os.path.exists(path):
        os.remove(path)

    return redirect(f"/profile/{name}")
