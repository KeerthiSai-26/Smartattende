import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, datetime

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    return sqlite3.connect("attendance.db", check_same_thread=False)

conn = get_connection()
cursor = conn.cursor()

# ---------------- CREATE TABLES ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS student (
    sid INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    roll_no TEXT UNIQUE NOT NULL,
    dept TEXT,
    email TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    att_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sid INTEGER,
    att_date TEXT,
    att_time TEXT,
    status TEXT,
    UNIQUE (sid, att_date)
)
""")

conn.commit()

# ---------------- FUNCTIONS ----------------
def add_student(sid, name, roll, dept, email):
    try:
        cursor.execute(
            "INSERT INTO student VALUES (?,?,?,?,?)",
            (sid, name, roll, dept, email)
        )
        conn.commit()
        return True
    except:
        return False


def mark_attendance(sid):
    today = date.today().isoformat()
    time_now = datetime.now().strftime("%H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO attendance (sid, att_date, att_time, status) VALUES (?,?,?,?)",
            (sid, today, time_now, "Present")
        )
        conn.commit()
        return True
    except:
        return False


def get_students():
    return pd.read_sql("SELECT * FROM student", conn)


def get_attendance():
    return pd.read_sql("SELECT * FROM attendance", conn)


# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Smart Attendance System", layout="centered")

st.title("📘 Smart Attendance System")

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Student", "Mark Attendance", "View Students", "View Attendance"]
)

# ---------------- ADD STUDENT ----------------
if menu == "Add Student":
    st.subheader("➕ Add Student")

    sid = st.number_input("Student ID", min_value=1, step=1)
    name = st.text_input("Student Name")
    roll = st.text_input("Roll Number")
    dept = st.text_input("Department")
    email = st.text_input("Email")

    if st.button("Add Student"):
        if name and roll:
            if add_student(sid, name, roll, dept, email):
                st.success("Student added successfully ✅")
            else:
                st.error("Student ID or Roll No already exists ❌")
        else:
            st.warning("Please fill required fields")

# ---------------- MARK ATTENDANCE ----------------
elif menu == "Mark Attendance":
    st.subheader("🕒 Mark Attendance")

    sid = st.number_input("Enter Student ID", min_value=1, step=1)

    if st.button("Mark Present"):
        if mark_attendance(sid):
            st.success("Attendance marked successfully ✅")
        else:
            st.warning("Attendance already marked or Student not found ❌")

# ---------------- VIEW STUDENTS ----------------
elif menu == "View Students":
    st.subheader("👨‍🎓 Student List")
    df = get_students()
    st.dataframe(df)

# ---------------- VIEW ATTENDANCE ----------------
elif menu == "View Attendance":
    st.subheader("📊 Attendance Records")
    df = get_attendance()
    st.dataframe(df)
