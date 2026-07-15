from dotenv import load_dotenv
load_dotenv()
import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()

    # Managers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS managers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL UNIQUE,
            email TEXT
        )
    """)

    # Employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'employee'
        )
    """)

    # Leave requests table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leave_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            employee_name TEXT,
            department TEXT,
            manager_name TEXT,
            leave_type TEXT,
            start_date TEXT,
            end_date TEXT,
            duration_days INTEGER,
            reason TEXT,
            status TEXT DEFAULT 'pending',
            approval_token TEXT,
            submitted_at TEXT
        )
    """)

    # Seed managers if empty
    cursor.execute("SELECT COUNT(*) FROM managers")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO managers (name, department, email) VALUES (?, ?, ?)
        """, [
            ("Sarah Tan",    "Sales",       "sarah.tan@company.com"),
            ("James Lim",    "Admin",       "james.lim@company.com"),
            ("Priya Nair",   "Engineering", "priya.nair@company.com"),
            ("Michael Wong", "Finance",     "michael.wong@company.com"),
            ("Rachel Ng",    "HR",          "rachel.ng@company.com"),
        ])

        # Seed employees if empty
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO employees (employee_id, name, department, role) VALUES (?, ?, ?, ?)
        """, [
            (1001, "Alex Chen",     "Engineering", "employee"),
            (1002, "Peter Tan",    "Sales",       "employee"),
            (1003, "Amy Chua",     "Admin",       "employee"),
            (1004, "John Lee",     "Finance",     "employee"),
            (1005, "Siti Rahimah", "HR",          "employee"),
            (2001, "Sarah Tan",    "Sales",       "manager"),
            (2002, "James Lim",    "Admin",       "manager"),
            (2003, "Priya Nair",   "Engineering", "manager"),
            (2004, "Michael Wong", "Finance",     "manager"),
            (2005, "Rachel Ng",    "HR",          "manager"),
        ])

    conn.commit()
    conn.close()


def get_employee_by_id(employee_id: int):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT employee_id, name, department, role FROM employees WHERE employee_id = ?",
        (employee_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "employee_id": row[0],
            "name": row[1],
            "department": row[2],
            "role": row[3]
        }
    return None


def get_manager_by_department(department: str):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, department, email FROM managers WHERE department = ?",
        (department,)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"name": row[0], "department": row[1], "email": row[2]}
    return None


def get_all_departments():
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT department FROM managers ORDER BY department")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]


def save_leave_request(employee_id, employee_name, department,
                       manager_name, leave_type, start_date,
                       end_date, duration_days, reason, approval_token):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO leave_requests
        (employee_id, employee_name, department, manager_name,
         leave_type, start_date, end_date, duration_days, 
         reason, approval_token, submitted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        employee_id, employee_name, department, manager_name,
        leave_type, start_date, end_date, duration_days, reason,
        approval_token,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    request_id = cursor.lastrowid
    conn.close()
    return request_id


def get_all_requests():
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leave_requests ORDER BY submitted_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_pending_requests():
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM leave_requests
        WHERE status = 'pending'
        ORDER BY submitted_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_request_by_id(request_id: int):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM leave_requests WHERE id = ?",
        (request_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0],
            "employee_id": row[1],
            "employee_name": row[2],
            "department": row[3],
            "manager_name": row[4],
            "leave_type": row[5],
            "start_date": row[6],
            "end_date": row[7],
            "duration_days": row[8],
            "reason": row[9],
            "status": row[10],
            "approval_token": row[11],
            "submitted_at": row[12]
        }
    return None


def update_request_status(request_id: int, status: str):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE leave_requests SET status = ? WHERE id = ?",
        (status, request_id)
    )
    conn.commit()
    conn.close()

def get_request_by_token(token: str):
    conn = sqlite3.connect("leave_requests.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM leave_requests WHERE approval_token = ?",
        (token,)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "id": row[0],
            "employee_id": row[1],
            "employee_name": row[2],
            "department": row[3],
            "manager_name": row[4],
            "leave_type": row[5],
            "start_date": row[6],
            "end_date": row[7],
            "duration_days": row[8],
            "reason": row[9],
            "status": row[10],
            "approval_token": row[11],
            "submitted_at": row[12]
        }
    return None