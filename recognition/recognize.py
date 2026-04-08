import cv2
import face_recognition
import os
import time

def capture_face(username=None):
    # 🔥 Try multiple camera indexes
    cam = cv2.VideoCapture(0, cv2.CAP_V4L2)

    if not cam.isOpened():
        cam = cv2.VideoCapture(1)

    if not cam.isOpened():
        print("❌ Camera not working")
        return None, None

    while True:
        ret, frame = cam.read()

        if not ret or frame is None:
            continue

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_locations(rgb)

        cv2.imshow("Capture Face (Press ESC to exit)", frame)

        # 🔥 If face detected → capture
        if len(faces) > 0:
            encodings = face_recognition.face_encodings(rgb, faces)

            img_path = None
            if username:
                os.makedirs("static/faces", exist_ok=True)
                img_path = f"static/faces/{username}_{int(time.time())}.jpg"
                cv2.imwrite(img_path, frame)

            cam.release()
            cv2.destroyAllWindows()

            return encodings[0], img_path

        # ESC key to cancel
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cam.release()
    cv2.destroyAllWindows()
    return None, None
