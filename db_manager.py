import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exam_monitor.db")

def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates necessary tables."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suspicious_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            score REAL NOT NULL,
            event_type TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def log_event(student_id, score, event_type):
    """Logs a suspicious event to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO suspicious_events (student_id, timestamp, score, event_type)
        VALUES (?, ?, ?, ?)
    """, (str(student_id), timestamp, float(score), event_type))
    conn.commit()
    conn.close()
    print(f"[DB] Logged suspicious event for Student {student_id} (Score: {score:.2f}, Type: {event_type})")

def get_all_events():
    """Fetches all logged suspicious events sorted by timestamp descending."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM suspicious_events ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_student_summary():
    """
    Aggregates data to summarize activity per student.
    Returns lists of dictionaries with student_id, incident_count, max_score, and risk_level.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            student_id, 
            COUNT(*) as incident_count, 
            MAX(score) as max_score 
        FROM suspicious_events 
        GROUP BY student_id
    """)
    rows = cursor.fetchall()
    conn.close()
    
    summary = []
    for row in rows:
        data = dict(row)
        score = data["max_score"]
        if score >= 0.75:
            data["risk_level"] = "HIGH"
        elif score >= 0.5:
            data["risk_level"] = "MEDIUM"
        else:
            data["risk_level"] = "LOW"
        summary.append(data)
    
    # Sort by risk level priority (HIGH -> MEDIUM -> LOW) and then max score descending
    risk_priority = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    summary.sort(key=lambda x: (risk_priority[x["risk_level"]], -x["max_score"]))
    
    return summary

def clear_db():
    """Clears all suspicious events (useful for resetting)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM suspicious_events")
    conn.commit()
    conn.close()
    print("[DB] Database cleared.")

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at:", DB_PATH)
