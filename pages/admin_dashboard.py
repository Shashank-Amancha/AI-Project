"""
pages/admin_dashboard.py  —  Full admin portal
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from components.widgets import *
from components.charts  import *
from core.database import (StudentRepo, TeacherRepo, ClassRepo, SubjectRepo,
                            TimetableRepo, AttendanceRepo, Session, Database)


# ── Sidebar ───────────────────────────────────────────────
class AdminSidebar(tk.Frame):
    ITEMS = [
        ("dashboard",  "📊  Dashboard"),
        ("students",   "👥  Students"),
        ("teachers",   "👨‍🏫  Teachers"),
        ("attendance", "📝  Attendance"),
        ("timetable",  "📅  Timetable"),
        ("reports",    "📈  Reports"),
        ("profile",    "⚙  Settings"),
    ]

    def __init__(self, parent, on_nav, on_logout):
        super().__init__(parent, bg=TH["bg"], width=240)
        self.pack_propagate(False)
        self.on_nav   = on_nav
        self.buttons  = {}
        self._build(on_logout)

    def _build(self, on_logout):
        # Logo section
        logo_frame = tk.Frame(self, bg=TH["bg"], pady=32)
        logo_frame.pack(fill="x", padx=24)
        
        tk.Label(logo_frame, text="🎓", bg=TH["bg"],
                 font=("Segoe UI Emoji", 24)).pack(side="left")
        
        brand = tk.Frame(logo_frame, bg=TH["bg"])
        brand.pack(side="left", padx=12)
        tk.Label(brand, text="EduPortal", bg=TH["bg"],
                 fg=TH["accent"], font=(FONT, 16, "bold")).pack(anchor="w")
        tk.Label(brand, text="Admin Console", bg=TH["bg"],
                 fg=TH["muted"], font=(FONT, 8, "bold")).pack(anchor="w")

        tk.Frame(self, bg=TH["border"], height=1).pack(fill="x", padx=20, pady=(0, 20))

        # Navigation Items
        for key, label in self.ITEMS:
            btn_frame = tk.Frame(self, bg=TH["bg"], padx=12, pady=2)
            btn_frame.pack(fill="x")
            
            btn = tk.Button(btn_frame, text=f"  {label}", bg=TH["bg"],
                            fg=TH["muted"], relief="flat",
                            font=(FONT, 11), anchor="w",
                            padx=16, pady=10, cursor="hand2",
                            activebackground=TH["bg3"],
                            activeforeground=TH["text"],
                            command=lambda k=key: self.on_nav(k))
            btn.pack(fill="x")
            
            def on_enter(e, b=btn):
                if self.buttons.get("active") != key:
                    b.config(bg=TH["bg3"], fg=TH["text"])
            
            def on_leave(e, b=btn, k=key):
                if self.buttons.get("active") == k:
                    b.config(bg=TH["accent"], fg=TH["white"])
                else:
                    b.config(bg=TH["bg"], fg=TH["muted"])

            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            self.buttons[key] = btn

        # Bottom section
        tk.Frame(self, bg=TH["bg"]).pack(expand=True)
        tk.Frame(self, bg=TH["border"], height=1).pack(fill="x", padx=20, pady=12)
        
        logout_btn = tk.Button(self, text="  🚪  Logout", bg=TH["bg"],
                             fg=TH["red"], relief="flat", font=(FONT, 11, "bold"),
                             anchor="w", padx=28, pady=12, cursor="hand2",
                             activebackground=TH["bg3"],
                             command=on_logout)
        logout_btn.pack(fill="x", pady=(0, 20))

    def set_active(self, key):
        self.buttons["active"] = key
        for k, btn in self.buttons.items():
            if k == "active": continue
            if k == key:
                btn.config(bg=TH["accent"], fg=TH["white"])
                btn.master.config(bg=TH["bg"]) # Ensure frame bg matches
            else:
                btn.config(bg=TH["bg"], fg=TH["muted"])


# ── Admin Dashboard ───────────────────────────────────────
class AdminDashboardPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app

    def on_show(self):
        for w in self.winfo_children(): w.destroy()
        self._build()

    def _build(self):
        # Header / Topbar
        topbar = tk.Frame(self, bg=TH["bg2"], height=80)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        
        header_inner = tk.Frame(topbar, bg=TH["bg2"])
        header_inner.pack(fill="both", expand=True, padx=32)
        
        title_frame = tk.Frame(header_inner, bg=TH["bg2"])
        title_frame.pack(side="left", pady=18)
        tk.Label(title_frame, text="System Overview",
                 bg=TH["bg2"], fg=TH["text"], font=(FONT, 18, "bold")).pack(anchor="w")
        tk.Label(title_frame, text=date.today().strftime('%A, %d %B %Y'),
                 bg=TH["bg2"], fg=TH["muted"], font=(FONT, 10)).pack(anchor="w")
        
        user_info = tk.Frame(header_inner, bg=TH["bg2"])
        user_info.pack(side="right", pady=20)
        tk.Label(user_info, text="Administrator", bg=TH["bg2"], 
                 fg=TH["text"], font=(FONT, 10, "bold")).pack(side="right")
        tk.Label(user_info, text="Logged in as: ", bg=TH["bg2"], 
                 fg=TH["muted"], font=(FONT, 10)).pack(side="right")

        Separator(self).pack(fill="x", padx=32)

        # Scrollable Area
        scroll_canvas = tk.Canvas(self, bg=TH["bg2"], highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        scroll_canvas.pack(fill="both", expand=True)
        
        inner = tk.Frame(scroll_canvas, bg=TH["bg2"])
        win   = scroll_canvas.create_window((0,0), window=inner, anchor="nw")
        
        inner.bind("<Configure>", lambda e: scroll_canvas.configure(
            scrollregion=scroll_canvas.bbox("all")))
        scroll_canvas.bind("<Configure>", lambda e: scroll_canvas.itemconfig(
            win, width=e.width))

        pad = tk.Frame(inner, bg=TH["bg2"])
        pad.pack(fill="both", expand=True, padx=32, pady=24)

        # Stats Row
        students = StudentRepo.get_all()
        teachers = TeacherRepo.get_all()
        classes  = ClassRepo.get_all()
        comp     = AttendanceRepo.get_all_class_comparison()

        stats_row = tk.Frame(pad, bg=TH["bg2"])
        stats_row.pack(fill="x", pady=(0, 32))
        for i,(title,val,icon,color) in enumerate([
            ("Total Students", len(students), "👥", TH["accent"]),
            ("Total Faculty",  len(teachers), "👨‍🏫", TH["green"]),
            ("Active Classes", len(classes),  "🏫", TH["purple"]),
            ("Avg Attendance", "84%",         "📈", TH["yellow"]),
        ]):
            c = StatCard(stats_row, title, val, icon, color)
            c.grid(row=0, column=i, padx=8, sticky="ew")
            stats_row.columnconfigure(i, weight=1)

        # Content Grid (Charts)
        grid = tk.Frame(pad, bg=TH["bg2"])
        grid.pack(fill="x", pady=(0, 24))
        grid.columnconfigure(0, weight=2)
        grid.columnconfigure(1, weight=1)

        # Left Column: Attendance Chart
        chart_card = Card(grid)
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        
        tk.Label(chart_card, text="Class Performance", bg=TH["card"],
                 fg=TH["text"], font=(FONT, 12, "bold")).pack(anchor="w", padx=20, pady=(18, 0))
        tk.Label(chart_card, text="Average attendance percentage per class", bg=TH["card"],
                 fg=TH["muted"], font=(FONT, 9)).pack(anchor="w", padx=20, pady=(2, 10))
        
        w = class_comparison_bar(chart_card, comp)
        w.pack(padx=12, pady=(0, 16), fill="both", expand=True)

        # Right Column: Distribution
        dist_card = Card(grid)
        dist_card.grid(row=0, column=1, sticky="nsew")
        
        tk.Label(dist_card, text="Status Distribution", bg=TH["card"],
                 fg=TH["text"], font=(FONT, 12, "bold")).pack(anchor="w", padx=20, pady=(18, 0))
        
        total_p = sum(r.get("present") or 0 for r in comp)
        total_a = sum((r.get("total") or 0) - (r.get("present") or 0) - (r.get("late") or 0) for r in comp)
        total_l = sum(r.get("late") or 0 for r in comp)
        
        w2 = pie_chart(dist_card, total_p, total_a, total_l)
        w2.pack(padx=12, pady=(10, 16), fill="both", expand=True)

        # Bottom Row: Alerts & Recent Activity
        bottom_row = tk.Frame(pad, bg=TH["bg2"])
        bottom_row.pack(fill="x", pady=(8, 0))
        
        # Low Attendance Alert
        all_students_summary = []
        for s in students:
            summ = AttendanceRepo.get_student_summary(s["id"])
            if summ["total"] > 0 and summ["percentage"] < 75:
                all_students_summary.append({**s, **summ})

        if all_students_summary:
            alert = Card(bottom_row)
            alert.pack(fill="x")
            
            header = tk.Frame(alert, bg=TH["card"])
            header.pack(fill="x", padx=20, pady=(18, 12))
            
            tk.Label(header, text="Critical Attendance Alerts", bg=TH["card"],
                     fg=TH["red"], font=(FONT, 12, "bold")).pack(side="left")
            tk.Label(header, text=f"({len(all_students_summary)} students below 75%)", 
                     bg=TH["card"], fg=TH["muted"], font=(FONT, 10)).pack(side="left", padx=10)
            
            # Alert Items Grid
            items_grid = tk.Frame(alert, bg=TH["card"])
            items_grid.pack(fill="x", padx=20, pady=(0, 20))
            
            for i, s in enumerate(all_students_summary[:6]):
                r = i // 2
                c = i % 2
                
                item = tk.Frame(items_grid, bg=TH["bg3"], padx=12, pady=10)
                item.grid(row=r, column=c, sticky="ew", padx=5, pady=5)
                items_grid.columnconfigure(c, weight=1)
                
                tk.Label(item, text=s['name'], bg=TH["bg3"], 
                         fg=TH["text"], font=(FONT, 10, "bold")).pack(side="left")
                tk.Label(item, text=f"• {s['class_name']}", bg=TH["bg3"], 
                         fg=TH["muted"], font=(FONT, 9)).pack(side="left", padx=8)
                tk.Label(item, text=f"{s['percentage']}%", bg=TH["bg3"], 
                         fg=TH["red"], font=(FONT, 10, "bold")).pack(side="right")



# ── Students Page ─────────────────────────────────────────
class AdminStudentsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Student Management",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")
        Button(topbar, "+ Add Student", command=self._add_dialog,
               color=TH["green"]).pack(side="right", padx=20, pady=10)

        # Filter bar
        fbar = tk.Frame(self, bg=TH["bg2"])
        fbar.pack(fill="x", padx=24, pady=10)
        tk.Label(fbar, text="Filter by Class:", bg=TH["bg2"],
                 fg=TH["muted"], font=(FONT, 10)).pack(side="left")
        self.class_var = tk.StringVar()
        classes = ["All"] + [c["class_name"] for c in ClassRepo.get_all()]
        cb = ttk.Combobox(fbar, textvariable=self.class_var, values=classes,
                          state="readonly", width=18, font=(FONT, 10))
        cb.set("All"); cb.pack(side="left", padx=8)
        cb.bind("<<ComboboxSelected>>", lambda e: self._refresh())

        # Search
        tk.Label(fbar, text="Search:", bg=TH["bg2"], fg=TH["muted"],
                 font=(FONT, 10)).pack(side="left", padx=(20, 0))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._refresh())
        se = Entry(fbar); se.config(textvariable=self.search_var, width=20)
        se.pack(side="left", padx=8, ipady=4)

        cols = ("hall_ticket","name","class_name","contact","dob")
        heads = ("Hall Ticket","Name","Class","Contact","DOB")
        tf, self.tree = ScrollableTree(self, cols, heads, height=18)
        tf.pack(fill="both", expand=True, padx=24, pady=(0, 8))
        self.tree.column("hall_ticket", width=100)
        self.tree.column("name",        width=180)
        self.tree.column("class_name",  width=140)
        self.tree.column("contact",     width=120)
        self.tree.column("dob",         width=100)

        btn_row = tk.Frame(self, bg=TH["bg2"])
        btn_row.pack(fill="x", padx=24, pady=(0, 12))
        Button(btn_row, "✏ Edit", command=self._edit_dialog,
               color=TH["accent"]).pack(side="left", padx=(0, 8))
        DangerButton(btn_row, "🗑 Delete",
                     command=self._delete).pack(side="left")
        self._refresh()

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        students = StudentRepo.get_all()
        cls_filter = self.class_var.get()
        q = self.search_var.get().lower() if hasattr(self, "search_var") else ""
        for i, s in enumerate(students):
            if cls_filter and cls_filter != "All" and s.get("class_name") != cls_filter:
                continue
            if q and q not in s["name"].lower() and q not in s["hall_ticket"].lower():
                continue
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=s["id"], tags=(tag,), values=(
                s["hall_ticket"], s["name"], s.get("class_name",""),
                s.get("contact",""), str(s.get("dob","")) ))

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a student first.")
            return None
        return sel[0]

    def _add_dialog(self):
        classes = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        class_ids  = {c["class_name"]: c["id"] for c in classes}

        def save(data):
            cid = class_ids.get(data.get("class_name"))
            if not cid:
                messagebox.showerror("Error","Please select a class."); return
            try:
                StudentRepo.add(data["hall_ticket"], data["name"],
                                cid, data["contact"], data["dob"])
                self._refresh()
                toast(self.winfo_toplevel(), "Student added successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        FormDialog(self.winfo_toplevel(), "Add New Student", [
            ("Hall Ticket Number *", "hall_ticket", "entry", None),
            ("Full Name *",          "name",        "entry", None),
            ("Class *",              "class_name",  "combo", class_opts),
            ("Contact",              "contact",     "entry", None),
            ("DOB (YYYY-MM-DD)",     "dob",         "entry", None),
            ("Password",             "password",    "password", None),
        ], save)

    def _edit_dialog(self):
        sid = self._get_selected()
        if not sid: return
        row = Database.fetchone("SELECT s.*, c.class_name FROM students s LEFT JOIN classes c ON c.id=s.class_id WHERE s.id=?", (sid,))
        classes = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        class_ids  = {c["class_name"]: c["id"] for c in classes}

        def save(data):
            cid = class_ids.get(data.get("class_name"))
            StudentRepo.update(sid, data["name"], cid, data["contact"])
            self._refresh()
            toast(self.winfo_toplevel(), "Student updated!")

        FormDialog(self.winfo_toplevel(), "Edit Student", [
            ("Full Name", "name",       "entry", None),
            ("Class",     "class_name", "combo", class_opts),
            ("Contact",   "contact",    "entry", None),
        ], save, initial=row)

    def _delete(self):
        sid = self._get_selected()
        if not sid: return
        if messagebox.askyesno("Delete", "Delete this student and all their attendance?"):
            StudentRepo.delete(sid)
            self._refresh()
            toast(self.winfo_toplevel(), "Student deleted.", color=TH["red"])


# ── Teachers Page ─────────────────────────────────────────
class AdminTeachersPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Teacher Management",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")
        Button(topbar, "+ Add Teacher", command=self._add_dialog,
               color=TH["green"]).pack(side="right", padx=20, pady=10)

        cols  = ("emp_id","name","subject_name","contact")
        heads = ("Emp ID","Name","Subject","Contact")
        tf, self.tree = ScrollableTree(self, cols, heads, height=20)
        tf.pack(fill="both", expand=True, padx=24, pady=16)

        btn_row = tk.Frame(self, bg=TH["bg2"])
        btn_row.pack(fill="x", padx=24, pady=(0, 12))
        Button(btn_row, "✏ Edit", command=self._edit_dialog,
               color=TH["accent"]).pack(side="left", padx=(0, 8))
        DangerButton(btn_row, "🗑 Delete", command=self._delete).pack(side="left")
        self._refresh()

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i, t in enumerate(TeacherRepo.get_all()):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=t["id"], tags=(tag,), values=(
                t["emp_id"], t["name"], t.get("subject_name",""), t.get("contact","")))

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select","Select a teacher first."); return None
        return sel[0]

    def _add_dialog(self):
        subjects = SubjectRepo.get_all()
        sub_opts = [s["subject_name"] for s in subjects]
        sub_ids  = {s["subject_name"]: s["id"] for s in subjects}

        def save(data):
            sid = sub_ids.get(data.get("subject"))
            try:
                TeacherRepo.add(data["emp_id"], data["name"], sid, data["contact"])
                self._refresh()
                toast(self.winfo_toplevel(), "Teacher added!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        FormDialog(self.winfo_toplevel(), "Add New Teacher", [
            ("Employee ID *", "emp_id",   "entry", None),
            ("Full Name *",   "name",     "entry", None),
            ("Subject",       "subject",  "combo", sub_opts),
            ("Contact",       "contact",  "entry", None),
        ], save)

    def _edit_dialog(self):
        tid = self._get_selected()
        if not tid: return
        row = Database.fetchone(
            "SELECT t.*, s.subject_name FROM teachers t LEFT JOIN subjects s ON s.id=t.subject_id WHERE t.id=?", (tid,))
        subjects = SubjectRepo.get_all()
        sub_opts = [s["subject_name"] for s in subjects]
        sub_ids  = {s["subject_name"]: s["id"] for s in subjects}

        def save(data):
            sid = sub_ids.get(data.get("subject"))
            TeacherRepo.update(tid, data["name"], sid, data["contact"])
            self._refresh()
            toast(self.winfo_toplevel(), "Teacher updated!")

        FormDialog(self.winfo_toplevel(), "Edit Teacher", [
            ("Full Name", "name",         "entry", None),
            ("Subject",   "subject_name", "combo", sub_opts),
            ("Contact",   "contact",      "entry", None),
        ], save, initial=row)

    def _delete(self):
        tid = self._get_selected()
        if not tid: return
        if messagebox.askyesno("Delete","Delete this teacher?"):
            TeacherRepo.delete(tid)
            self._refresh()
            toast(self.winfo_toplevel(), "Teacher deleted.", color=TH["red"])


# ── Attendance Page ───────────────────────────────────────
class AdminAttendancePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Attendance Records",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)
        classes = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        self.class_map = {c["class_name"]: c["id"] for c in classes}

        tk.Label(ctrl, text="Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.cls_var = tk.StringVar()
        cb = ttk.Combobox(ctrl, textvariable=self.cls_var, values=class_opts,
                          state="readonly", width=18, font=(FONT,10))
        if class_opts: cb.set(class_opts[0])
        cb.pack(side="left", padx=8)
        Button(ctrl, "Load", command=self._refresh,
               color=TH["accent"]).pack(side="left")

        cols  = ("date","period","name","hall_ticket","subject","status","teacher")
        heads = ("Date","Period","Student","Hall Ticket","Subject","Status","Marked By")
        tf, self.tree = ScrollableTree(self, cols, heads, height=20)
        tf.pack(fill="both", expand=True, padx=24, pady=(0, 12))
        self.tree.column("date",        width=100)
        self.tree.column("period",      width=60)
        self.tree.column("name",        width=160)
        self.tree.column("hall_ticket", width=90)
        self.tree.column("subject",     width=140)
        self.tree.column("status",      width=80)
        self.tree.column("teacher",     width=140)

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        cls_name = self.cls_var.get()
        if not cls_name: return
        cid  = self.class_map.get(cls_name)
        rows = AttendanceRepo.get_recent(cid, 100)
        status_colors = {"Present": "good", "Absent": "low", "Late": "odd"}
        for i, r in enumerate(rows):
            tag = status_colors.get(r["status"], "even")
            self.tree.insert("", "end", tags=(tag,), values=(
                str(r["date"]), r["period"], r["name"],
                r["hall_ticket"], r.get("subject_name",""),
                r["status"], r.get("teacher_name","")))


# ── Timetable Page ────────────────────────────────────────
class AdminTimetablePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh_table()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Timetable Management",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)
        classes = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        self.class_map = {c["class_name"]: c["id"] for c in classes}
        self.class_ids = {c["id"]: c["class_name"] for c in classes}

        tk.Label(ctrl, text="Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.cls_var = tk.StringVar()
        cb = ttk.Combobox(ctrl, textvariable=self.cls_var, values=class_opts,
                          state="readonly", width=18, font=(FONT,10))
        if class_opts: cb.set(class_opts[0])
        cb.pack(side="left", padx=8)
        Button(ctrl, "View", command=self._refresh_table,
               color=TH["accent"]).pack(side="left")
        Button(ctrl, "Edit Slot", command=self._edit_slot,
               color=TH["yellow"]).pack(side="left", padx=8)

        self.table_frame = tk.Frame(self, bg=TH["bg2"])
        self.table_frame.pack(fill="both", expand=True, padx=24)

    def _refresh_table(self):
        for w in self.table_frame.winfo_children(): w.destroy()
        cls = self.cls_var.get()
        if not cls: return
        cid  = self.class_map.get(cls)
        rows = TimetableRepo.get_for_class(cid)
        tt   = {}
        for r in rows:
            tt.setdefault(r["day"], {})[r["period"]] = r

        days    = TimetableRepo.DAYS
        periods = TimetableRepo.PERIODS

        # Header
        hdr = tk.Frame(self.table_frame, bg=TH["bg3"])
        hdr.pack(fill="x", pady=(10, 2))
        tk.Label(hdr, text="Period", bg=TH["bg3"], fg=TH["muted"],
                 font=(FONT,10,"bold"), width=8).grid(row=0,column=0,padx=2,pady=8)
        for j, day in enumerate(days):
            tk.Label(hdr, text=day, bg=TH["bg3"], fg=TH["muted"],
                     font=(FONT,10,"bold"), width=16).grid(row=0,column=j+1,padx=2,pady=8)

        for i, period in enumerate(periods):
            row_bg = TH["card"] if i % 2 == 0 else TH["bg3"]
            row_frame = tk.Frame(self.table_frame, bg=row_bg)
            row_frame.pack(fill="x", pady=1)
            tk.Label(row_frame, text=f"P{period}", bg=row_bg, fg=TH["muted"],
                     font=(FONT,10,"bold"), width=8).grid(row=0,column=0,padx=2,pady=8)
            for j, day in enumerate(days):
                slot = tt.get(day, {}).get(period, {})
                sub  = slot.get("subject_name","—")
                tea  = slot.get("teacher_name","")
                cell = tk.Frame(row_frame, bg=row_bg)
                cell.grid(row=0, column=j+1, padx=4, pady=4)
                tk.Label(cell, text=sub, bg=row_bg, fg=TH["text"],
                         font=(FONT,10,"bold"), width=14).pack()
                tk.Label(cell, text=tea[:16] if tea else "", bg=row_bg,
                         fg=TH["muted"], font=(FONT,8)).pack()

    def _edit_slot(self):
        classes  = ClassRepo.get_all()
        subjects = SubjectRepo.get_all()
        teachers = TeacherRepo.get_all()
        sub_ids  = {s["subject_name"]: s["id"] for s in subjects}
        tea_ids  = {t["name"]: t["id"] for t in teachers}
        cls_ids  = {c["class_name"]: c["id"] for c in classes}

        def save(data):
            cid = cls_ids.get(data["class_name"])
            sid = sub_ids.get(data["subject"])
            tid = tea_ids.get(data["teacher"])
            per = int(data["period"]) if data["period"].isdigit() else 1
            TimetableRepo.upsert(cid, data["day"], per, sid, tid)
            self._refresh_table()
            toast(self.winfo_toplevel(), "Timetable slot updated!")

        FormDialog(self.winfo_toplevel(), "Edit Timetable Slot", [
            ("Class",   "class_name", "combo", [c["class_name"] for c in classes]),
            ("Day",     "day",        "combo", TimetableRepo.DAYS),
            ("Period",  "period",     "combo", [str(p) for p in TimetableRepo.PERIODS]),
            ("Subject", "subject",    "combo", [s["subject_name"] for s in subjects]),
            ("Teacher", "teacher",    "combo", [t["name"] for t in teachers]),
        ], save)


# ── Reports Page ──────────────────────────────────────────
class AdminReportsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Reports & Analytics",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)
        classes    = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        self.class_map = {c["class_name"]: c["id"] for c in classes}
        tk.Label(ctrl, text="Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.cls_var = tk.StringVar()
        cb = ttk.Combobox(ctrl, textvariable=self.cls_var, values=class_opts,
                          state="readonly", width=18, font=(FONT,10))
        if class_opts: cb.set(class_opts[0])
        cb.pack(side="left", padx=8)
        Button(ctrl, "Generate", command=self._refresh,
               color=TH["accent"]).pack(side="left")

        self.chart_frame = tk.Frame(self, bg=TH["bg2"])
        self.chart_frame.pack(fill="both", expand=True, padx=24)

    def _refresh(self):
        for w in self.chart_frame.winfo_children(): w.destroy()
        cls = self.cls_var.get()
        if not cls: return
        cid  = self.class_map.get(cls)
        data = AttendanceRepo.get_class_summary(cid)
        comp = AttendanceRepo.get_all_class_comparison()

        row1 = tk.Frame(self.chart_frame, bg=TH["bg2"])
        row1.pack(fill="x", pady=(10, 8))

        c1 = Card(row1); c1.pack(side="left", fill="both", expand=True, padx=(0,8))
        tk.Label(c1, text=f"Student Attendance — {cls}", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w", padx=10, pady=(8,0))
        w1 = attendance_bar_chart(c1, data, "")
        w1.pack(padx=6, pady=(0,8))

        total_p = sum(int(d.get("present") or 0) for d in data)
        total_a = sum(int(d.get("absent")  or 0) for d in data)
        total_l = sum(int(d.get("late")    or 0) for d in data)
        c2 = Card(row1); c2.pack(side="left", fill="both", expand=True)
        tk.Label(c2, text="Attendance Distribution", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w", padx=10, pady=(8,0))
        w2 = pie_chart(c2, total_p, total_a, total_l, "")
        w2.pack(padx=6, pady=(0,8))

        row2 = tk.Frame(self.chart_frame, bg=TH["bg2"])
        row2.pack(fill="x", pady=(0, 10))
        c3 = Card(row2); c3.pack(fill="x")
        tk.Label(c3, text="Class-wise Comparison", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w", padx=10, pady=(8,0))
        w3 = class_comparison_bar(c3, comp, "")
        w3.pack(padx=6, pady=(0,8))


# ── Admin Profile ─────────────────────────────────────────
class AdminProfilePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): pass

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Admin Profile",
                 bg=TH["bg"], fg=TH["text"], font=(FONT, 13, "bold")).pack(side="left")

        center = tk.Frame(self, bg=TH["bg2"])
        center.place(relx=0.5, rely=0.4, anchor="center")

        card = Card(center)
        card.pack(ipadx=40, ipady=30)
        tk.Label(card, text="👑", bg=TH["card"],
                 font=("Segoe UI Emoji", 56)).pack(pady=(20, 8))
        tk.Label(card, text="Administrator", bg=TH["card"],
                 fg=TH["text"], font=(FONT, 18, "bold")).pack()
        tk.Label(card, text="@admin", bg=TH["card"],
                 fg=TH["muted"], font=(FONT, 11)).pack(pady=(4, 0))
        tk.Label(card, text="Greenfield College of Arts & Science",
                 bg=TH["card"], fg=TH["accent"], font=(FONT, 10)).pack(pady=(4, 20))

        tk.Frame(card, bg=TH["border"], height=1).pack(fill="x", padx=20, pady=(0, 16))
        for lbl, val in [("Role","System Administrator"),
                          ("Access","Full Access"),
                          ("System","Attendance Management v2.0")]:
            row = tk.Frame(card, bg=TH["card"])
            row.pack(fill="x", padx=24, pady=4)
            tk.Label(row, text=lbl+":", bg=TH["card"], fg=TH["muted"],
                     font=(FONT,10), width=14, anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=TH["card"], fg=TH["text"],
                     font=(FONT,10)).pack(side="left")


# ── Admin App ─────────────────────────────────────────────
class AdminApp(tk.Frame):
    def __init__(self, parent, on_logout):
        super().__init__(parent, bg=TH["bg2"])
        self.on_logout = on_logout
        self.pages     = {}
        self._build()
        self.nav("dashboard")

    def _build(self):
        self.sidebar = AdminSidebar(self, self.nav, self._logout)
        self.sidebar.pack(side="left", fill="y")
        self.content = tk.Frame(self, bg=TH["bg2"])
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {
            "dashboard":  AdminDashboardPage(self.content, self),
            "students":   AdminStudentsPage(self.content, self),
            "teachers":   AdminTeachersPage(self.content, self),
            "attendance": AdminAttendancePage(self.content, self),
            "timetable":  AdminTimetablePage(self.content, self),
            "reports":    AdminReportsPage(self.content, self),
            "profile":    AdminProfilePage(self.content, self),
        }

    def nav(self, key):
        for p in self.pages.values(): p.pack_forget()
        page = self.pages.get(key)
        if page:
            page.pack(fill="both", expand=True)
            self.after(10, lambda: self._on_show_safe(page))
        self.sidebar.set_active(key)

    def _on_show_safe(self, page):
        try:
            if hasattr(page, "on_show"): page.on_show()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load page:\n{e}")

    def _logout(self):
        Session.logout()
        self.on_logout()
