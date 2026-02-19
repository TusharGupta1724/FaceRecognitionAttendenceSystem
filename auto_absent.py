import sqlite3
from datetime import datetime, time

# ---------- TIME CONTROL ----------
AUTO_ABSENT_TIME = time(19, 0, 0)  # 7:00 PM

current_time = datetime.now().time()

if current_time < AUTO_ABSENT_TIME:
    print("Auto-absent not allowed before 7:00 PM.")
    exit()

print("Running auto-absent system...")

# ---------- DATABASE ----------
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

today_date = datetime.now().strftime("%Y-%m-%d")

# Get all students
cursor.execute("SELECT prn FROM students")
all_students = cursor.fetchall()

for student in all_students:
    prn = student[0]

    # Check if attendance already exists today
    cursor.execute("""
        SELECT * FROM attendance
        WHERE prn = ? AND date = ?
    """, (prn, today_date))

    record = cursor.fetchone()

    if record is None:
        cursor.execute("""
            INSERT INTO attendance (prn, date, time, status)
            VALUES (?, ?, ?, ?)
        """, (prn, today_date, "19:00:00", "Absent"))

        print(f"Absent marked for {prn}")

conn.commit()
conn.close()

print("Auto-absent completed successfully!")

