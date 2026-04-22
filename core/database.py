"""
core/database.py  —  SQLite version (no MySQL needed)
Auto-creates college_ams.db with all tables + sample data on first run.
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "college_ams.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def fetchall(sql, params=()):
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]


def fetchone(sql, params=()):
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None


def execute(sql, params=()):
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid


# ── Session ───────────────────────────────────────────────
class Session:
    _data = {}

    @classmethod
    def login(cls, user_id, username, role, profile=None):
        cls._data = {"user_id": user_id, "username": username,
                     "role": role, "profile": profile or {},
                     "logged_in_at": datetime.now()}

    @classmethod
    def logout(cls):
        cls._data = {}

    @classmethod
    def is_logged_in(cls):
        return bool(cls._data)

    @classmethod
    def get(cls, key, default=None):
        return cls._data.get(key, default)

    @classmethod
    def role(cls):
        return cls._data.get("role", "")

    @classmethod
    def profile(cls):
        return cls._data.get("profile", {})


# ── Schema ────────────────────────────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    subject_id INTEGER,
    contact TEXT,
    user_id INTEGER
);
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hall_ticket TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    class_id INTEGER,
    contact TEXT,
    dob TEXT,
    user_id INTEGER
);
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    period INTEGER NOT NULL,
    subject_id INTEGER,
    teacher_id INTEGER,
    UNIQUE(class_id, day, period)
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    period INTEGER NOT NULL,
    subject_id INTEGER,
    status TEXT NOT NULL,
    marked_by INTEGER,
    marked_at TEXT DEFAULT (datetime('now')),
    UNIQUE(student_id, date, period)
);
"""


def _seed():
    if fetchone("SELECT COUNT(*) as c FROM users")["c"] > 0:
        return

    with get_conn() as conn:
        conn.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                     ("admin","admin123","admin"))

        subjects = ["Mathematics","English","Science","Social Studies",
                    "Computer Science","Physics","Chemistry","Biology",
                    "Physical Education","Hindi"]
        conn.executemany("INSERT OR IGNORE INTO subjects(subject_name) VALUES(?)",
                         [(s,) for s in subjects])

        classes = ["Class 6","Class 7","Class 8","Class 9","Class 10",
                   "Class 11-Science","Class 11-Commerce",
                   "Class 12-Science","Class 12-Commerce"]
        conn.executemany("INSERT OR IGNORE INTO classes(class_name) VALUES(?)",
                         [(c,) for c in classes])
        conn.commit()

        teacher_data = [
            ("T001","Dr. Ramesh Kumar",   "Mathematics",      "9876500001"),
            ("T002","Ms. Priya Sharma",   "English",          "9876500002"),
            ("T003","Mr. Suresh Babu",    "Science",          "9876500003"),
            ("T004","Mrs. Anitha Nair",   "Social Studies",   "9876500004"),
            ("T005","Mr. Vikram Singh",   "Computer Science", "9876500005"),
            ("T006","Ms. Kavitha Reddy",  "Physics",          "9876500006"),
            ("T007","Dr. Arjun Menon",    "Chemistry",        "9876500007"),
            ("T008","Mrs. Deepa Iyer",    "Biology",          "9876500008"),
        ]
        for emp_id, name, subject_name, contact in teacher_data:
            uid = conn.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                (emp_id,"teach123","teacher")).lastrowid
            sub = conn.execute("SELECT id FROM subjects WHERE subject_name=?",
                               (subject_name,)).fetchone()
            sub_id = sub[0] if sub else None
            conn.execute(
                "INSERT INTO teachers(emp_id,name,subject_id,contact,user_id) VALUES(?,?,?,?,?)",
                (emp_id, name, sub_id, contact, uid))
        conn.commit()

        cls10 = conn.execute("SELECT id FROM classes WHERE class_name='Class 10'").fetchone()[0]
        cls9  = conn.execute("SELECT id FROM classes WHERE class_name='Class 9'").fetchone()[0]
        cls8  = conn.execute("SELECT id FROM classes WHERE class_name='Class 8'").fetchone()[0]

        students_data = [
            ("HT001","Arun Kumar",      cls10,"9500001001","2006-03-15"),
            ("HT002","Bhavya Priya",    cls10,"9500001002","2006-07-22"),
            ("HT003","Chandan Reddy",   cls10,"9500001003","2006-01-10"),
            ("HT004","Divya Lakshmi",   cls10,"9500001004","2006-11-05"),
            ("HT005","Elan Cheran",     cls10,"9500001005","2006-09-18"),
            ("HT006","Fathima Begum",   cls10,"9500001006","2006-05-30"),
            ("HT007","Gowtham Raja",    cls10,"9500001007","2006-02-14"),
            ("HT008","Harini Devi",     cls10,"9500001008","2006-08-25"),
            ("HT009","Imran Khan",      cls10,"9500001009","2006-06-12"),
            ("HT010","Janani Suresh",   cls10,"9500001010","2006-04-03"),
            ("HT011","Karthik Selvan",  cls10,"9500001011","2006-12-20"),
            ("HT012","Lavanya Mohan",   cls10,"9500001012","2006-10-08"),
            ("HT013","Manoj Vijay",     cls10,"9500001013","2006-03-17"),
            ("HT014","Nithya Priya",    cls10,"9500001014","2006-07-29"),
            ("HT015","Om Prakash",      cls10,"9500001015","2006-01-11"),
            ("HT016","Pavithra Raj",    cls9, "9500002001","2007-09-23"),
            ("HT017","Rahul Sharma",    cls9, "9500002002","2007-05-14"),
            ("HT018","Sneha Gupta",     cls9, "9500002003","2007-11-30"),
            ("HT019","Tarun Mehta",     cls9, "9500002004","2007-03-07"),
            ("HT020","Uma Devi",        cls9, "9500002005","2007-07-19"),
            ("HT021","Vishal Patel",    cls9, "9500002006","2007-01-25"),
            ("HT022","Wasim Akram",     cls9, "9500002007","2007-09-10"),
            ("HT023","Xena Roy",        cls9, "9500002008","2007-04-16"),
            ("HT024","Yamini Krishna",  cls9, "9500002009","2007-08-02"),
            ("HT025","Zaheer Abbas",    cls9, "9500002010","2007-12-11"),
            ("HT026","Akash Joshi",     cls8, "9500003001","2008-06-05"),
            ("HT027","Bhumi Patel",     cls8, "9500003002","2008-02-18"),
            ("HT028","Chirag Shah",     cls8, "9500003003","2008-10-24"),
            ("HT029","Diya Nair",       cls8, "9500003004","2008-04-09"),
            ("HT030","Edwin Thomas",    cls8, "9500003005","2008-08-13"),
        ]
        for ht, name, cid, contact, dob in students_data:
            uid = conn.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                (ht,"pass123","student")).lastrowid
            conn.execute(
                "INSERT INTO students(hall_ticket,name,class_id,contact,dob,user_id) VALUES(?,?,?,?,?,?)",
                (ht, name, cid, contact, dob, uid))
        conn.commit()

        def tid(emp): return conn.execute("SELECT id FROM teachers WHERE emp_id=?", (emp,)).fetchone()[0]
        def sid(sub): return conn.execute("SELECT id FROM subjects WHERE subject_name=?", (sub,)).fetchone()[0]

        t1,t2,t3,t4,t5 = tid("T001"),tid("T002"),tid("T003"),tid("T004"),tid("T005")
        sm,se,ss,sc,scs = sid("Mathematics"),sid("English"),sid("Science"),sid("Social Studies"),sid("Computer Science")

        tt = []
        sched10 = {
            "Monday":   [(sm,t1),(se,t2),(ss,t3),(sc,t4),(scs,t5)],
            "Tuesday":  [(se,t2),(sm,t1),(scs,t5),(ss,t3),(sc,t4)],
            "Wednesday":[(ss,t3),(sc,t4),(sm,t1),(se,t2),(scs,t5)],
            "Thursday": [(sc,t4),(scs,t5),(se,t2),(sm,t1),(ss,t3)],
            "Friday":   [(scs,t5),(ss,t3),(sc,t4),(se,t2),(sm,t1)],
            "Saturday": [(sm,t1),(se,t2),(ss,t3),(sc,t4),(scs,t5)],
        }
        sched9 = {
            "Monday":   [(se,t2),(ss,t3),(sm,t1),(scs,t5),(sc,t4)],
            "Tuesday":  [(sm,t1),(sc,t4),(se,t2),(ss,t3),(scs,t5)],
            "Wednesday":[(sc,t4),(sm,t1),(scs,t5),(se,t2),(ss,t3)],
            "Thursday": [(ss,t3),(scs,t5),(sc,t4),(sm,t1),(se,t2)],
            "Friday":   [(scs,t5),(se,t2),(sm,t1),(sc,t4),(ss,t3)],
            "Saturday": [(sm,t1),(ss,t3),(se,t2),(scs,t5),(sc,t4)],
        }
        for day, slots in sched10.items():
            for p, (sub_id, tea_id) in enumerate(slots, 1):
                tt.append((cls10, day, p, sub_id, tea_id))
        for day, slots in sched9.items():
            for p, (sub_id, tea_id) in enumerate(slots, 1):
                tt.append((cls9, day, p, sub_id, tea_id))

        conn.executemany(
            "INSERT OR IGNORE INTO timetable(class_id,day,period,subject_id,teacher_id) VALUES(?,?,?,?,?)", tt)
        conn.commit()


def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA)
        conn.commit()
    _seed()


# ── Auth ──────────────────────────────────────────────────
class AuthRepo:
    @staticmethod
    def login_admin(username, password):
        return fetchone(
            "SELECT * FROM users WHERE username=? AND password=? AND role='admin'",
            (username, password))

    @staticmethod
    def login_teacher(emp_id, password):
        return fetchone(
            """SELECT u.id, u.username, u.role,
                      t.id as teacher_id, t.name, t.emp_id, t.contact,
                      s.subject_name
               FROM users u
               JOIN teachers t ON t.user_id=u.id
               LEFT JOIN subjects s ON s.id=t.subject_id
               WHERE u.username=? AND u.password=? AND u.role='teacher'""",
            (emp_id, password))

    @staticmethod
    def login_student(hall_ticket, password):
        return fetchone(
            """SELECT u.id, u.username, u.role,
                      st.id as student_id, st.name, st.hall_ticket,
                      st.contact, st.dob, st.class_id, c.class_name
               FROM users u
               JOIN students st ON st.user_id=u.id
               LEFT JOIN classes c ON c.id=st.class_id
               WHERE u.username=? AND u.password=? AND u.role='student'""",
            (hall_ticket, password))


# ── Student Repo ──────────────────────────────────────────
class StudentRepo:
    @staticmethod
    def get_all():
        return fetchall("""SELECT s.*, c.class_name FROM students s
               LEFT JOIN classes c ON c.id=s.class_id
               ORDER BY c.class_name, s.name""")

    @staticmethod
    def get_by_class(class_id):
        return fetchall("SELECT * FROM students WHERE class_id=? ORDER BY name", (class_id,))

    @staticmethod
    def add(hall_ticket, name, class_id, contact, dob, password="pass123"):
        uid = execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                      (hall_ticket, password, "student"))
        execute("INSERT INTO students(hall_ticket,name,class_id,contact,dob,user_id) VALUES(?,?,?,?,?,?)",
                (hall_ticket, name, class_id, contact, dob, uid))

    @staticmethod
    def update(sid, name, class_id, contact):
        execute("UPDATE students SET name=?, class_id=?, contact=? WHERE id=?",
                (name, class_id, contact, sid))

    @staticmethod
    def delete(sid):
        execute("DELETE FROM attendance WHERE student_id=?", (sid,))
        row = fetchone("SELECT user_id FROM students WHERE id=?", (sid,))
        execute("DELETE FROM students WHERE id=?", (sid,))
        if row: execute("DELETE FROM users WHERE id=?", (row["user_id"],))


# ── Teacher Repo ──────────────────────────────────────────
class TeacherRepo:
    @staticmethod
    def get_all():
        return fetchall("""SELECT t.*, s.subject_name FROM teachers t
               LEFT JOIN subjects s ON s.id=t.subject_id ORDER BY t.name""")

    @staticmethod
    def add(emp_id, name, subject_id, contact, password="teach123"):
        uid = execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                      (emp_id, password, "teacher"))
        execute("INSERT INTO teachers(emp_id,name,subject_id,contact,user_id) VALUES(?,?,?,?,?)",
                (emp_id, name, subject_id, contact, uid))

    @staticmethod
    def update(tid, name, subject_id, contact):
        execute("UPDATE teachers SET name=?, subject_id=?, contact=? WHERE id=?",
                (name, subject_id, contact, tid))

    @staticmethod
    def delete(tid):
        row = fetchone("SELECT user_id FROM teachers WHERE id=?", (tid,))
        execute("UPDATE timetable SET teacher_id=NULL WHERE teacher_id=?", (tid,))
        execute("DELETE FROM teachers WHERE id=?", (tid,))
        if row: execute("DELETE FROM users WHERE id=?", (row["user_id"],))


# ── Class & Subject Repo ──────────────────────────────────
class ClassRepo:
    @staticmethod
    def get_all():
        return fetchall("SELECT * FROM classes ORDER BY class_name")

    @staticmethod
    def add(name):
        execute("INSERT INTO classes(class_name) VALUES(?)", (name,))

    @staticmethod
    def delete(cid):
        execute("DELETE FROM classes WHERE id=?", (cid,))


class SubjectRepo:
    @staticmethod
    def get_all():
        return fetchall("SELECT * FROM subjects ORDER BY subject_name")


# ── Timetable Repo ────────────────────────────────────────
class TimetableRepo:
    DAYS    = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
    PERIODS = [1, 2, 3, 4, 5]

    @staticmethod
    def get_for_class(class_id):
        return fetchall("""SELECT tt.*, s.subject_name, t.name as teacher_name, t.emp_id
               FROM timetable tt
               LEFT JOIN subjects s ON s.id=tt.subject_id
               LEFT JOIN teachers t ON t.id=tt.teacher_id
               WHERE tt.class_id=? ORDER BY tt.day, tt.period""", (class_id,))

    @staticmethod
    def get_for_teacher(teacher_id):
        return fetchall("""SELECT tt.*, s.subject_name, c.class_name, c.id as class_id
               FROM timetable tt
               LEFT JOIN subjects s ON s.id=tt.subject_id
               LEFT JOIN classes c ON c.id=tt.class_id
               WHERE tt.teacher_id=? ORDER BY tt.day, tt.period""", (teacher_id,))

    @staticmethod
    def upsert(class_id, day, period, subject_id, teacher_id):
        execute("""INSERT INTO timetable(class_id,day,period,subject_id,teacher_id)
                   VALUES(?,?,?,?,?)
                   ON CONFLICT(class_id,day,period)
                   DO UPDATE SET subject_id=excluded.subject_id,
                                 teacher_id=excluded.teacher_id""",
                (class_id, day, period, subject_id, teacher_id))


# ── Attendance Repo ───────────────────────────────────────
class AttendanceRepo:
    @staticmethod
    def mark(student_id, att_date, period, subject_id, status, marked_by):
        try:
            execute("""INSERT INTO attendance(student_id,date,period,subject_id,status,marked_by)
                       VALUES(?,?,?,?,?,?)
                       ON CONFLICT(student_id,date,period)
                       DO UPDATE SET status=excluded.status, marked_by=excluded.marked_by""",
                    (student_id, att_date, period, subject_id, status, marked_by))
            return True, "OK"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def is_marked(class_id, att_date, period):
        return fetchone("""SELECT COUNT(*) as cnt FROM attendance a
               JOIN students s ON s.id=a.student_id
               WHERE s.class_id=? AND a.date=? AND a.period=?""",
               (class_id, att_date, period))

    @staticmethod
    def get_for_class_date(class_id, att_date, period):
        return fetchall("""SELECT a.*, st.name, st.hall_ticket FROM attendance a
               JOIN students st ON st.id=a.student_id
               WHERE st.class_id=? AND a.date=? AND a.period=?
               ORDER BY st.name""", (class_id, att_date, period))

    @staticmethod
    def get_student_summary(student_id):
        row = fetchone("""SELECT COUNT(*) as total,
                      SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                      SUM(CASE WHEN status='Late'    THEN 1 ELSE 0 END) as late,
                      SUM(CASE WHEN status='Absent'  THEN 1 ELSE 0 END) as absent
               FROM attendance WHERE student_id=?""", (student_id,))
        if not row: return {"total":0,"present":0,"late":0,"absent":0,"percentage":0}
        t=row["total"] or 0; p=row["present"] or 0
        la=row["late"] or 0; ab=row["absent"] or 0
        pct=round((p+la)/t*100,1) if t>0 else 0
        return {"total":t,"present":p,"late":la,"absent":ab,"percentage":pct}

    @staticmethod
    def get_class_summary(class_id):
        return fetchall("""SELECT st.id, st.name, st.hall_ticket,
                      COUNT(a.id) as total,
                      SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) as present,
                      SUM(CASE WHEN a.status='Late'    THEN 1 ELSE 0 END) as late,
                      SUM(CASE WHEN a.status='Absent'  THEN 1 ELSE 0 END) as absent,
                      ROUND(
                        (SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END)+
                         SUM(CASE WHEN a.status='Late'    THEN 1 ELSE 0 END))*100.0
                        / NULLIF(COUNT(a.id),0),1) as percentage
               FROM students st
               LEFT JOIN attendance a ON a.student_id=st.id
               WHERE st.class_id=? GROUP BY st.id ORDER BY st.name""", (class_id,))

    @staticmethod
    def get_monthly_trend(student_id, year, month):
        return fetchall("""SELECT date, COUNT(*) as total,
                      SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                      SUM(CASE WHEN status='Late'    THEN 1 ELSE 0 END) as late
               FROM attendance WHERE student_id=?
                 AND strftime('%Y',date)=? AND strftime('%m',date)=?
               GROUP BY date ORDER BY date""",
               (student_id, str(year), f"{month:02d}"))

    @staticmethod
    def get_recent_for_student(student_id, limit=100):
        return fetchall("""SELECT a.date, a.period, s.subject_name, a.status
               FROM attendance a
               LEFT JOIN subjects s ON s.id=a.subject_id
               WHERE a.student_id=?
               ORDER BY a.date DESC, a.period LIMIT ?""", (student_id, limit))

    @staticmethod
    def get_all_class_comparison():
        return fetchall("""SELECT c.class_name,
                      COUNT(a.id) as total,
                      SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) as present,
                      SUM(CASE WHEN a.status='Late'    THEN 1 ELSE 0 END) as late,
                      ROUND(
                        (SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END)+
                         SUM(CASE WHEN a.status='Late'    THEN 1 ELSE 0 END))*100.0
                        / NULLIF(COUNT(a.id),0),1) as percentage
               FROM classes c
               LEFT JOIN students st ON st.class_id=c.id
               LEFT JOIN attendance a ON a.student_id=st.id
               GROUP BY c.id ORDER BY c.class_name""")

    @staticmethod
    def get_recent(class_id, limit=100):
        return fetchall("""SELECT a.date, a.period, st.name, st.hall_ticket,
                      sub.subject_name, a.status, t.name as teacher_name
               FROM attendance a
               JOIN students st ON st.id=a.student_id
               LEFT JOIN subjects sub ON sub.id=a.subject_id
               LEFT JOIN teachers t ON t.id=a.marked_by
               WHERE st.class_id=?
               ORDER BY a.date DESC, a.period LIMIT ?""", (class_id, limit))


# ── Database shim (used in admin pages) ───────────────────
class Database:
    @staticmethod
    def fetchone(sql, params=()):
        return fetchone(sql, params)

    @staticmethod
    def fetchall(sql, params=()):
        return fetchall(sql, params)

    @staticmethod
    def execute(sql, params=()):
        return execute(sql, params)
