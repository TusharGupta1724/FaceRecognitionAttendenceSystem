import cv2
import os
import sqlite3
import face_recognition
import numpy as np
from datetime import datetime, time

# ---------- SESSION TIME ----------
START_TIME = time(8, 0, 0)
END_TIME = time(22, 0, 0)

# ---------- DATABASE ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "attendance.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# ---------- LOAD KNOWN FACES ----------
cursor.execute("""
    SELECT prn, name, face_encoding 
    FROM students 
    WHERE face_encoding IS NOT NULL
""")
rows = cursor.fetchall()

known_face_encodings = []
known_prns = []
known_names = []

for prn, name, encoding_blob in rows:
    encoding = np.frombuffer(encoding_blob, dtype=np.float64)
    known_face_encodings.append(encoding)
    known_prns.append(prn)
    known_names.append(name)

print("Loaded known faces:", len(known_prns))

# ---------- START CAMERA ----------
video_capture = cv2.VideoCapture(0)

if not video_capture.isOpened():
    print("Camera not detected!")
    exit()

print("Starting live recognition system...")

process_this_frame = True
main_message = ""
footer_message = ""
box_color = (255, 255, 255)

while True:

    now = datetime.now()
    current_time = now.time()

    if not (START_TIME <= current_time <= END_TIME):
        print("Session closed.")
        break

    ret, frame = video_capture.read()
    if not ret:
        break

    # Resize for speed
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    if process_this_frame:
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        main_message = ""
        footer_message = ""

        for face_encoding, face_location in zip(face_encodings, face_locations):

            matches = face_recognition.compare_faces(
                known_face_encodings,
                face_encoding,
                tolerance=0.5
            )

            face_distances = face_recognition.face_distance(
                known_face_encodings,
                face_encoding
            )

            top, right, bottom, left = face_location

            # Scale back up
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            if len(face_distances) == 0:
                main_message = "Unknown Person"
                box_color = (0, 0, 255)  # Red

            else:
                best_match_index = np.argmin(face_distances)

                if matches[best_match_index]:

                    prn = known_prns[best_match_index]
                    name = known_names[best_match_index]
                    today = now.strftime("%Y-%m-%d")
                    time_now = now.strftime("%H:%M:%S")

                    cursor.execute("""
                        SELECT date, time FROM attendance
                        WHERE prn = ? AND date = ?
                    """, (prn, today))

                    record = cursor.fetchone()

                    if not record:
                        cursor.execute("""
                            INSERT INTO attendance (prn, date, time, status)
                            VALUES (?, ?, ?, ?)
                        """, (
                            prn,
                            today,
                            time_now,
                            "Present"
                        ))
                        conn.commit()

                        main_message = "Attendance Marked Successfully"
                        footer_message = f"{prn} | {name} | {today} | {time_now}"
                        box_color = (0, 255, 0)  # Green

                    else:
                        marked_date, marked_time = record
                        main_message = "Attendance Already Marked"
                        footer_message = f"{prn} | {name} | {marked_date} | {marked_time}"
                        box_color = (0, 255, 255)  # Yellow

                else:
                    main_message = "Unknown Person"
                    box_color = (0, 0, 255)  # Red

            # Draw face box
            cv2.rectangle(frame, (left, top), (right, bottom), box_color, 2)

    process_this_frame = not process_this_frame

    # ---------- MAIN MESSAGE (TOP) ----------
    if main_message:
        cv2.putText(
            frame,
            main_message,
            (30, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            box_color,
            2
        )

    # ---------- FOOTER MESSAGE (BOTTOM SMALL PROFESSIONAL STYLE) ----------
    if footer_message:
        cv2.rectangle(
            frame,
            (0, frame.shape[0] - 40),
            (frame.shape[1], frame.shape[0]),
            (0, 0, 0),
            -1
        )

        cv2.putText(
            frame,
            footer_message,
            (20, frame.shape[0] - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

    cv2.imshow("Live Attendance System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ---------- CLEANUP ----------
video_capture.release()
cv2.destroyAllWindows()
conn.close()

print("System closed.")
