import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

print("Starting database hardening...")

# 1️⃣ Create new attendance table with UNIQUE constraint
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prn TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT,
    status TEXT NOT NULL,
    UNIQUE(prn, date)
)
""")

# 2️⃣ Copy old data into new table
cursor.execute("""
INSERT OR IGNORE INTO attendance_new (prn, date, time, status)
SELECT prn, date, time, status FROM attendance
""")

# 3️⃣ Drop old table
cursor.execute("DROP TABLE attendance")

# 4️⃣ Rename new table
cursor.execute("ALTER TABLE attendance_new RENAME TO attendance")

# 5️⃣ Create performance index
cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_prn_date 
ON attendance(prn, date)
""")

conn.commit()
conn.close()

print("Database hardened successfully!")
print("Unique constraint added.")
print("Index created for faster queries.")


