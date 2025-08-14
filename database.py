import sqlite3
from datetime import datetime
import uuid

DB_NAME = "institute.db"

def get_connection():
    """Establishes a connection to the database, enabling foreign key support."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def generate_receipt_no():
    """Generates a unique receipt number."""
    return f"RCP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

def initialize_db():
    """Creates all necessary tables if they don't exist."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                fee INTEGER,
                duration INTEGER
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                course_id INTEGER,
                student_name TEXT,
                course_name TEXT,
                course_fee INTEGER,
                course_duration TEXT,
                enrollment_date TEXT,
                FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses (id) ON DELETE CASCADE
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                enrollment_id INTEGER,
                amount INTEGER,
                receipt_no TEXT UNIQUE,
                date TEXT,
                FOREIGN KEY (enrollment_id) REFERENCES enrollments (id) ON DELETE CASCADE
            )
        """)

def add_course(name, fee, duration):
    with get_connection() as conn:
        conn.execute("INSERT INTO courses (name, fee, duration) VALUES (?, ?, ?)", (name, fee, duration))

def update_course(course_id, name, fee, duration):
    with get_connection() as conn:
        conn.execute("UPDATE courses SET name=?, fee=?, duration=? WHERE id=?", (name, fee, duration, course_id))

def get_courses():
    with get_connection() as conn:
        return conn.execute("SELECT id, name, fee, duration FROM courses ORDER BY name").fetchall()

def delete_course(course_id):
    ### DEBUG ###: Check if we are reaching the database function
    print(f"### DEBUG ###: 3. DATABASE: Executing delete for course ID: {course_id}")
    try:
        with get_connection() as conn:
            conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
        print(f"### DEBUG ###: 4. DATABASE: Deletion successful for course ID: {course_id}")
    except Exception as e:
        print(f"### DEBUG ###: 4. DATABASE: ERROR during deletion for course ID {course_id}: {e}")

def course_exists(name, exclude_id=None):
    with get_connection() as conn:
        query = "SELECT 1 FROM courses WHERE LOWER(name) = LOWER(?)"
        params = [name]
        if exclude_id:
            query += " AND id != ?"
            params.append(exclude_id)
        res = conn.execute(query, tuple(params)).fetchone()
        return res is not None

# ... (rest of the database.py file is unchanged) ...
def generate_student_id():
    year = datetime.now().year
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0] + 1
        return f"STU{year}-{str(count).zfill(4)}"

def add_student(name, phone, email, address):
    student_id = generate_student_id()
    with get_connection() as conn:
        conn.execute('INSERT INTO students (student_id, name, phone, email, address) VALUES (?, ?, ?, ?, ?)',
                     (student_id, name, phone, email, address))

def update_student(sid, name, phone, email, address):
    with get_connection() as conn:
        conn.execute("UPDATE students SET name=?, phone=?, email=?, address=? WHERE id=?", (name, phone, email, address, sid))

def get_students():
    with get_connection() as conn:
        return conn.execute("SELECT id, student_id, name, phone, email, address FROM students ORDER BY name").fetchall()

def delete_student(student_id):
    print(f"### DEBUG ###: 3. DATABASE: Executing delete for student ID: {student_id}")
    try:
        with get_connection() as conn:
            conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        print(f"### DEBUG ###: 4. DATABASE: Deletion successful for student ID: {student_id}")
    except Exception as e:
        print(f"### DEBUG ###: 4. DATABASE: ERROR during deletion for student ID {student_id}: {e}")


def enroll_student(student_id, student_name, course_id, course_name, fee, duration, date):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO enrollments (student_id, student_name, course_id, course_name, course_fee, course_duration, enrollment_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (student_id, student_name, course_id, course_name, fee, duration, date))

def get_all_students():
    with get_connection() as conn:
        return conn.execute("SELECT id, student_id, name FROM students ORDER BY name").fetchall()

def get_all_courses():
    with get_connection() as conn:
        return conn.execute("SELECT id, name, fee, duration FROM courses ORDER BY name").fetchall()

def get_student_enrollments(student_id):
    with get_connection() as conn:
        rows = conn.execute("SELECT course_id, id FROM enrollments WHERE student_id = ?", (student_id,)).fetchall()
        return {row[0]: row[1] for row in rows} # {course_id: enrollment_id}

def get_enrollments_by_student_identifier(identifier):
    query = """
        SELECT e.id, s.name, e.course_name, e.course_fee, IFNULL(SUM(p.amount), 0) AS paid
        FROM enrollments e
        JOIN students s ON e.student_id = s.id
        LEFT JOIN payments p ON e.id = p.enrollment_id
        WHERE s.id LIKE ? OR s.student_id LIKE ? OR s.name LIKE ?
        GROUP BY e.id, s.name, e.course_name, e.course_fee
        ORDER BY s.name, e.course_name
    """
    search_term = f"%{identifier}%"
    with get_connection() as conn:
        return conn.execute(query, (search_term, search_term, search_term)).fetchall()

def add_payment(enrollment_id, amount, date):
    receipt_no = generate_receipt_no()
    with get_connection() as conn:
        conn.execute("INSERT INTO payments (enrollment_id, amount, date, receipt_no) VALUES (?, ?, ?, ?)",
                     (enrollment_id, amount, date, receipt_no))
    return receipt_no

def get_payment_history(student_key, course_key=None):
    base_query = """
        SELECT p.id, p.receipt_no, s.student_id, s.name, e.course_name, p.amount, p.date
        FROM payments p
        JOIN enrollments e ON p.enrollment_id = e.id
        JOIN students s ON e.student_id = s.id
        WHERE (s.name LIKE ? OR s.student_id LIKE ?)
    """
    params = [f"%{student_key}%", f"%{student_key}%"]
    if course_key:
        base_query += " AND e.course_name LIKE ?"
        params.append(f"%{course_key}%")
    
    base_query += " ORDER BY p.date DESC"
    
    with get_connection() as conn:
        return conn.execute(base_query, tuple(params)).fetchall()

def can_unenroll(enrollment_id):
    if enrollment_id is None: return False
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM payments WHERE enrollment_id = ?", (enrollment_id,)).fetchone()[0]
        return count == 0

def unenroll_student(enrollment_id):
    if not can_unenroll(enrollment_id):
        return False, "Cannot unenroll, payment has been made."
    with get_connection() as conn:
        conn.execute("DELETE FROM enrollments WHERE id = ?", (enrollment_id,))
        return True, "Successfully unenrolled."