import os
import sqlite3
import face_recognition
import numpy as np

# ---------- DATABASE CONNECTION ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "attendance.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

face_data_path = os.path.join(BASE_DIR, "face_data")

print("Starting face training...")

for prn_folder in os.listdir(face_data_path):

    folder_path = os.path.join(face_data_path, prn_folder)

    if not os.path.isdir(folder_path):
        continue

    encodings_list = []

    # 🔥 This loop must be inside PRN loop
    for image_name in os.listdir(folder_path):

        # Skip non-image files
        if not image_name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        image_path = os.path.join(folder_path, image_name)

        image = face_recognition.load_image_file(image_path)
        face_encodings = face_recognition.face_encodings(image)

        if face_encodings:
            encodings_list.append(face_encodings[0])

    # After processing all images of this PRN
    if encodings_list:
        average_encoding = np.mean(encodings_list, axis=0)
        encoding_bytes = average_encoding.tobytes()

        cursor.execute("""
            UPDATE students
            SET face_encoding = ?
            WHERE prn = ?
        """, (encoding_bytes, prn_folder))

        conn.commit()
        print(f"Encoding saved for PRN: {prn_folder}")
    else:
        print(f"No face detected for PRN: {prn_folder}")

print("Training completed successfully!")
conn.close()
