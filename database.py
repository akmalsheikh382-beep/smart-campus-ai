import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.getcwd(), "complaints.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def create_database():
    with get_connection() as conn:
        cursor = conn.cursor()

        # Complaints Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                department TEXT NOT NULL,
                status TEXT DEFAULT 'Submitted',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                assigned_at TIMESTAMP,
                resolved_at TIMESTAMP,
                resolution_notes TEXT,
                rating INTEGER,
                feedback TEXT
            )
        """)

        # Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        # Default Admin Credentials
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")

        # Default Student Credentials
        cursor.execute("SELECT * FROM users WHERE username = 'student1'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (username, password, role) VALUES ('student1', 'password', 'student')")

        conn.commit()

# ================= AUTHENTICATION FUNCTIONS =================

def verify_student(username, password):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?) AND password = ? AND role = 'student'",
            (username.strip(), password.strip())
        )
        return cursor.fetchone() is not None

def verify_admin(username, password):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?) AND password = ? AND role = 'admin'",
            (username.strip(), password.strip())
        )
        return cursor.fetchone() is not None

def register_student(username, password):
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, 'student')",
                (username.strip(), password.strip())
            )
            conn.commit()
            return True, "Account created successfully! Please login."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose another."

# ================= COMPLAINT MANAGEMENT =================

def add_complaint(name, email, complaint, category, priority, department, status="Submitted"):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO complaints
            (name, email, complaint, category, priority, department, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, email, complaint, category, priority, department, status))
        conn.commit()

def get_complaints():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM complaints ORDER BY id DESC")
        return cursor.fetchall()

def get_complaint_by_id(complaint_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,))
        return cursor.fetchone()

def update_complaint_status(complaint_id, status, resolution_notes=None, resolved_at=None):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE complaints
            SET status = ?, resolution_notes = ?, resolved_at = ?
            WHERE id = ?
        """, (status, resolution_notes, resolved_at, complaint_id))
        conn.commit()

def add_complaint_feedback(complaint_id, rating, feedback):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE complaints
            SET rating = ?, feedback = ?
            WHERE id = ?
        """, (rating, feedback, complaint_id))
        conn.commit()

create_database()