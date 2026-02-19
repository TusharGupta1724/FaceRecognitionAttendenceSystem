import streamlit as st
import sqlite3
import os
import bcrypt
import pandas as pd
import plotly.express as px
from datetime import datetime

# ---------- DATABASE CONNECTION ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db_path = os.path.join(BASE_DIR, "attendance.db")

conn = sqlite3.connect(db_path, check_same_thread=False)
cursor = conn.cursor()

# ---------- VERIFY ADMIN ----------
def verify_admin(username, password):
    cursor.execute("SELECT password FROM admins WHERE username = ?", (username,))
    result = cursor.fetchone()

    if result and bcrypt.checkpw(password.encode('utf-8'), result[0]):
        return True
    return False

# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------- LOGIN PAGE ----------
if not st.session_state.logged_in:
    st.title("Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if verify_admin(username, password):
            st.session_state.logged_in = True
            st.success("Login Successful")
            st.rerun()
        else:
            st.error("Invalid Credentials")

# ---------- DASHBOARD ----------
else:
    st.title("📊 Attendance Dashboard")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # ---------- STUDENTS TABLE ----------
    st.subheader("📋 Registered Students")

    students_df = pd.read_sql_query("""
        SELECT prn, name, roll_no, semester, division, batch
        FROM students
        ORDER BY CAST(roll_no AS INTEGER)
    """, conn)

    students_df = students_df.fillna("")
    students_df.columns = ["PRN", "Name", "Roll No", "Semester", "Division", "Batch"]

    st.dataframe(students_df, use_container_width=True)

    # ---------- ATTENDANCE SUMMARY ----------
    st.subheader("📈 Attendance Summary")

    attendance_df = pd.read_sql_query("""
        SELECT prn,
               COUNT(*) as total_days,
               SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as present_days
        FROM attendance
        GROUP BY prn
    """, conn)

    if not attendance_df.empty:
        attendance_df["Attendance %"] = (
            attendance_df["present_days"] / attendance_df["total_days"] * 100
        ).round(2)

        st.dataframe(attendance_df, use_container_width=True)
    else:
        st.info("No attendance records available yet.")

    # ---------- OVERALL STATISTICS ----------
    st.subheader("📊 Overall Statistics")

    stats_df = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_records,
            SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) as total_present,
            SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END) as total_absent
        FROM attendance
    """, conn)

    total = stats_df["total_records"][0] or 0
    present = stats_df["total_present"][0] or 0
    absent = stats_df["total_absent"][0] or 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Records", total)
    col2.metric("Total Present", present)
    col3.metric("Total Absent", absent)

    if total > 0:
        fig = px.pie(
            names=["Present", "Absent"],
            values=[present, absent],
            title="Attendance Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    # ==========================================================
    # 🔥 MONTHLY REPORT SECTION
    # ==========================================================

    st.subheader("📅 Monthly Attendance Report")

    selected_date = st.date_input("Select Any Date in Month")

    month = selected_date.strftime("%m")
    year = selected_date.strftime("%Y")

    monthly_df = pd.read_sql_query("""
        SELECT 
            s.prn,
            s.name,
            COUNT(a.date) AS total_days,
            SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_days,
            SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_days
        FROM students s
        LEFT JOIN attendance a 
            ON s.prn = a.prn
            AND strftime('%m', a.date) = ?
            AND strftime('%Y', a.date) = ?
        GROUP BY s.prn
        ORDER BY CAST(s.roll_no AS INTEGER)
    """, conn, params=(month, year))

    if not monthly_df.empty:

        monthly_df["Attendance %"] = (
            (monthly_df["present_days"] / monthly_df["total_days"]) * 100
        ).fillna(0).round(2)

        st.dataframe(monthly_df, use_container_width=True)

        # ---------- FIX PRN FORMAT FOR EXCEL ----------
        monthly_df["prn"] = monthly_df["prn"].astype(str)
        monthly_df["prn"] = "'" + monthly_df["prn"]

        csv_data = monthly_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Monthly Report",
            data=csv_data,
            file_name=f"monthly_report_{year}_{month}.csv",
            mime="text/csv"
        )

    else:
        st.info("No data available for selected month.")

    # ---------- MARK ATTENDANCE ----------
    st.subheader("📝 Mark Attendance")

    students_list = pd.read_sql_query("SELECT prn, name FROM students", conn)

    selected_student = st.selectbox(
        "Select Student",
        students_list["prn"] + " - " + students_list["name"]
    )

    status = st.selectbox("Status", ["Present", "Absent"])

    if st.button("Submit Attendance"):
        prn = selected_student.split(" - ")[0]
        now = datetime.now()

        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

        cursor.execute("""
            INSERT INTO attendance (prn, date, time, status)
            VALUES (?, ?, ?, ?)
        """, (prn, date, time, status))

        conn.commit()
        st.success("Attendance recorded successfully!")
        st.rerun()