import sqlite3
import pickle

def connect():
    return sqlite3.connect("data/users.db")

def create_table():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        name TEXT,
        password TEXT,
        face BLOB,
        image TEXT
    )
    """)

    conn.commit()
    conn.close()

def save_user(name, password, face, image):
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users VALUES (?, ?, ?, ?)",
        (name, password, pickle.dumps(face), image)
    )

    conn.commit()
    conn.close()

def get_users():
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users")
    data = cur.fetchall()

    conn.close()
    return data

def delete_user_from_db(name):
    conn = connect()
    cur = conn.cursor()

    cur.execute("DELETE FROM users WHERE name=?", (name,))
    conn.commit()
    conn.close()
