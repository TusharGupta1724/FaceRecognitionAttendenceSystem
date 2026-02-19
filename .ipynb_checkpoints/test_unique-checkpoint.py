import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

try:
    cursor.execute("""
        INSERT INTO attendance (prn, date, time, status)
        VALUES (?, ?, ?, ?)
    """, ("220105231014", "2026-02-18", "10:00:00", "Present"))
    conn.commit()
    print("Inserted successfully")
except Exception as e:
    print("Blocked by database:", e)

conn.close()
