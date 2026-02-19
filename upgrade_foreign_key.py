import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Enable foreign keys
cursor.execute("PRAGMA foreign_keys = ON")

print("Upgrading attendance table with foreign key constraint...")

# Create new table with foreign key
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prn TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT,
    status TEXT NOT NULL,
    UNIQUE(prn, date),
    FOREIGN KEY (prn) REFERENCES students(prn) ON DELETE CASCADE
)
""")

# Copy data
cursor.execute("""
INSERT OR IGNORE INTO attendance_new (prn, date, time, status)
SELECT prn, date, time, status FROM attendance
""")

# Replace old table
cursor.execute("DROP TABLE attendance")
cursor.execute("ALTER TABLE attendance_new RENAME TO attendance")

# Recreate index
cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_prn_date 
ON attendance(prn, date)
""")

conn.commit()
conn.close()

print("Foreign key constraint added successfully!")

