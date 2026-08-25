import sqlite3
from datetime import datetime, timedelta
from difflib import SequenceMatcher
import pandas as pd
from database import DB_PATH


# Similarity Detection
def calculate_similarity(text1, text2):
    """Calculate similarity between two texts (0-1)"""
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def find_similar_complaints(complaint_text, threshold=0.6):
    """Find similar complaints in database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, complaint FROM complaints")
    all_complaints = cursor.fetchall()
    conn.close()
    
    similar = []
    for comp_id, comp_text in all_complaints:
        similarity = calculate_similarity(complaint_text, comp_text)
        if similarity >= threshold and similarity < 1.0:
            similar.append({"id": comp_id, "similarity": similarity})
    
    return sorted(similar, key=lambda x: x['similarity'], reverse=True)[:3]


# Escalation Logic
def check_escalation_needed():
    """Check complaints that should be escalated"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Find complaints in progress for more than 7 days
    cursor.execute("""
        SELECT id, name, complaint, status FROM complaints
        WHERE status IN ('Submitted', 'Assigned', 'In Progress')
        AND created_at < datetime('now', '-7 days')
    """)
    
    escalated = cursor.fetchall()
    conn.close()
    
    # Auto-escalate to High priority
    if escalated:
        for comp_id, name, complaint, status in escalated:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE complaints
                SET priority = 'Critical'
                WHERE id = ?
            """, (comp_id,))
            conn.commit()
            conn.close()
    
    return escalated


# Demo Data Generator
def generate_demo_data():
    """Generate sample complaints for demo purposes"""
    demo_complaints = [
        {
            "name": "Rajesh Kumar",
            "email": "rajesh@college.edu",
            "complaint": "Wi-Fi is not working in the computer lab since yesterday",
            "category": "Network",
            "priority": "High",
            "department": "IT Department",
            "status": "Resolved",
            "resolution_notes": "Router restarted, internet restored",
            "rating": 5,
            "feedback": "Very quick resolution, impressed!"
        },
        {
            "name": "Priya Singh",
            "email": "priya@college.edu",
            "complaint": "Classroom fan is making strange noise",
            "category": "Classroom",
            "priority": "Medium",
            "department": "Administration",
            "status": "In Progress",
            "resolution_notes": None,
            "rating": None,
            "feedback": None
        },
        {
            "name": "Amit Patel",
            "email": "amit@college.edu",
            "complaint": "Laboratory computer system has stopped working",
            "category": "Laboratory",
            "priority": "High",
            "department": "Lab Department",
            "status": "Resolved",
            "resolution_notes": "Hardware replaced, system operational",
            "rating": 4,
            "feedback": "Good but took 3 days"
        },
        {
            "name": "Sarah Johnson",
            "email": "sarah@college.edu",
            "complaint": "Electricity is unavailable in hostel block C",
            "category": "Electricity",
            "priority": "High",
            "department": "Electrical Department",
            "status": "Resolved",
            "resolution_notes": "Power supply issue fixed",
            "rating": 5,
            "feedback": "Excellent! Fixed immediately"
        },
        {
            "name": "Vikram Sharma",
            "email": "vikram@college.edu",
            "complaint": "College bus was late by 45 minutes",
            "category": "Transport",
            "priority": "Medium",
            "department": "Transport Department",
            "status": "Assigned",
            "resolution_notes": None,
            "rating": None,
            "feedback": None
        },
        {
            "name": "Ananya Das",
            "email": "ananya@college.edu",
            "complaint": "Library closing time is too early",
            "category": "Library",
            "priority": "Low",
            "department": "Library Department",
            "status": "Submitted",
            "resolution_notes": None,
            "rating": None,
            "feedback": None
        },
        {
            "name": "Rohan Gupta",
            "email": "rohan@college.edu",
            "complaint": "Hostel water supply problem for 2 days",
            "category": "Hostel",
            "priority": "High",
            "department": "Hostel Department",
            "status": "Resolved",
            "resolution_notes": "Water tank repaired",
            "rating": 4,
            "feedback": "Fixed but took time"
        }
    ]
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for comp in demo_complaints:
        cursor.execute("""
            INSERT INTO complaints
            (name, email, complaint, category, priority, department, status, 
             resolution_notes, rating, feedback)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            comp["name"], comp["email"], comp["complaint"],
            comp["category"], comp["priority"], comp["department"],
            comp["status"], comp["resolution_notes"],
            comp["rating"], comp["feedback"]
        ))
    
    conn.commit()
    conn.close()


def is_demo_data_exists():
    """Check if demo data already exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM complaints")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


# Analytics Functions
def get_analytics_data():
    """Get all analytics data"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM complaints", conn)
    conn.close()
    
    if df.empty:
        return {
            "total": 0, "resolved": 0, "pending": 0,
            "avg_rating": 0, "resolution_time": 0
        }
    
    analytics = {
        "total": len(df),
        "resolved": (df["status"] == "Resolved").sum(),
        "pending": (df["status"].isin(["Submitted", "Assigned", "In Progress"])).sum(),
        "by_category": df["category"].value_counts().to_dict(),
        "by_priority": df["priority"].value_counts().to_dict(),
        "avg_rating": df["rating"].mean() or 0
    }
    
    return analytics


def get_complaint_stats_by_department():
    """Get complaints stats grouped by department"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM complaints", conn)
    conn.close()
    
    if df.empty:
        return {}
    
    stats = {}
    for dept in df["department"].unique():
        dept_data = df[df["department"] == dept]
        stats[dept] = {
            "total": len(dept_data),
            "resolved": (dept_data["status"] == "Resolved").sum(),
            "pending": (dept_data["status"].isin(["Submitted", "Assigned", "In Progress"])).sum(),
        }
    
    return stats


def get_priority_distribution():
    """Get distribution of complaints by priority"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM complaints", conn)
    conn.close()
    
    if df.empty:
        return {}
    
    return df["priority"].value_counts().to_dict()


def get_status_distribution():
    """Get distribution of complaints by status"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM complaints", conn)
    conn.close()
    
    if df.empty:
        return {}
    
    return df["status"].value_counts().to_dict()
