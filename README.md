# 🎓 CollegeAMS — Real-Time Attendance Management System
### Greenfield College of Arts & Science  |  SQLite Version

---

## 📦 Tech Stack
- **Python** + **Tkinter** (GUI)
- **SQLite** (`.db` file — no server needed!)
- **Matplotlib** (Charts)
- **OOP + Modular Architecture**

---

## ⚙️ Setup — 2 Steps Only!

### Step 1 — Install dependencies
```bash
pip install matplotlib numpy
```

### Step 2 — Run
```bash
python main.py
```

> The `college_ams.db` file is created automatically on first run with all tables and sample data. No database setup needed!

---

## 🔐 Login Credentials

### 👑 Admin
| Username | Password |
|----------|----------|
| admin    | admin123 |

### 👨‍🏫 Teachers (Employee ID)
| ID   | Password  | Name & Subject |
|------|-----------|----------------|
| T001 | teach123  | Dr. Ramesh Kumar — Mathematics |
| T002 | teach123  | Ms. Priya Sharma — English |
| T003 | teach123  | Mr. Suresh Babu — Science |
| T004 | teach123  | Mrs. Anitha Nair — Social Studies |
| T005 | teach123  | Mr. Vikram Singh — Computer Science |
| T006 | teach123  | Ms. Kavitha Reddy — Physics |
| T007 | teach123  | Dr. Arjun Menon — Chemistry |
| T008 | teach123  | Mrs. Deepa Iyer — Biology |

### 👨‍🎓 Students (Hall Ticket)
| Hall Ticket | Password | Class |
|-------------|----------|-------|
| HT001–HT015 | pass123  | Class 10 |
| HT016–HT025 | pass123  | Class 9  |
| HT026–HT030 | pass123  | Class 8  |

> **CAPTCHA** is shown on every login. Click ⟳ to refresh it.

---

## 📁 Project Structure
```
CollegeAMS/
├── main.py                      # App entry point
├── college_ams.db               # Auto-created SQLite database
├── requirements.txt
├── core/
│   └── database.py              # SQLite queries + seeding
├── components/
│   ├── widgets.py               # Reusable UI components
│   └── charts.py                # Matplotlib charts
└── pages/
    ├── welcome.py               # Welcome screen + Login pages
    ├── admin_dashboard.py       # Admin portal (7 pages)
    ├── teacher_dashboard.py     # Teacher portal (6 pages)
    └── student_dashboard.py     # Student portal (5 pages)
```

---

## 🖥️ Features

| Module | Features |
|--------|---------|
| 🔐 Login | CAPTCHA, 3 roles, session management |
| 👑 Admin | Students CRUD, Teachers CRUD, Attendance view, Timetable editor, Reports |
| 👨‍🏫 Teacher | Dashboard, Mark Attendance, Edit History, Timetable, Reports |
| 👨‍🎓 Student | Dashboard, Personal Attendance, Timetable, Reports, Profile |
| 📊 Charts | Bar, Pie, Line, Class Comparison — all with dark theme |
| ⚠️ Alerts | Low attendance (<75%) highlighted in red everywhere |
