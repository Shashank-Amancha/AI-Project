"""
pages/teacher_dashboard.py  —  Full teacher portal
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from components.widgets import *
from components.charts  import attendance_bar_chart, pie_chart, line_chart
from core.database import (TimetableRepo, AttendanceRepo, StudentRepo,
                            ClassRepo, Session, Database)


class TeacherSidebar(tk.Frame):
    ITEMS = [
        ("dashboard",  "📊  Dashboard"),
        ("attendance", "📝  Mark Attendance"),
        ("history",    "📅  Att. History"),
        ("timetable",  "🗓  My Timetable"),
        ("reports",    "📈  Reports"),
        ("profile",    "👤  Profile"),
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
        
        prof = Session.profile()
        tk.Label(brand, text=prof.get("name") or "Teacher", bg=TH["bg"],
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
                btn.master.config(bg=TH["bg"])
            else:
                btn.config(bg=TH["bg"], fg=TH["muted"])


class TeacherDashboard(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app

    def on_show(self):
        for w in self.winfo_children(): w.destroy()
        self._build()

    def _build(self):
        prof = Session.profile()
        # Header / Topbar
        topbar = tk.Frame(self, bg=TH["bg2"], height=80)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        
        header_inner = tk.Frame(topbar, bg=TH["bg2"])
        header_inner.pack(fill="both", expand=True, padx=32)
        
        title_frame = tk.Frame(header_inner, bg=TH["bg2"])
        title_frame.pack(side="left", pady=18)
        tk.Label(title_frame, text=f"Welcome, {prof.get('name') or ''}",
                 bg=TH["bg2"], fg=TH["text"], font=(FONT, 18, "bold")).pack(anchor="w")
        tk.Label(title_frame, text=date.today().strftime('%A, %d %B %Y'),
                 bg=TH["bg2"], fg=TH["muted"], font=(FONT, 10)).pack(anchor="w")
        
        user_info = tk.Frame(header_inner, bg=TH["bg2"])
        user_info.pack(side="right", pady=20)
        tk.Label(user_info, text="Faculty Member", bg=TH["bg2"], 
                 fg=TH["text"], font=(FONT, 10, "bold")).pack(side="right")
        tk.Label(user_info, text=f"ID: {prof.get('emp_id') or ''}   ", bg=TH["bg2"], 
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

        tid   = prof.get("teacher_id")
        slots = TimetableRepo.get_for_teacher(tid)
        today = date.today().strftime("%A")
        today_slots = [s for s in slots if s["day"] == today]

        # Stats Row
        srow = tk.Frame(pad, bg=TH["bg2"])
        srow.pack(fill="x", pady=(0, 32))
        for i,(title,val,icon,color) in enumerate([
            ("Today's Periods", len(today_slots), "🗓", TH["accent"]),
            ("Primary Subject", prof.get("subject_name","—"), "📚", TH["green"]),
            ("Employee ID",     prof.get("emp_id",""), "🪪", TH["purple"]),
            ("Attendance Status", "92%", "📊", TH["yellow"]),
        ]):
            c = StatCard(srow, title, val, icon, color)
            c.grid(row=0, column=i, padx=8, sticky="ew")
            srow.columnconfigure(i, weight=1)

        # Today's schedule
        sched = Card(pad)
        sched.pack(fill="x", pady=(0,24))
        
        header = tk.Frame(sched, bg=TH["card"])
        header.pack(fill="x", padx=24, pady=(20, 16))
        tk.Label(header, text=f"📋  Today's Schedule ({today})",
                 bg=TH["card"], fg=TH["text"], font=(FONT, 14, "bold")).pack(side="left")
        
        if today_slots:
            for slot in today_slots:
                r = tk.Frame(sched, bg=TH["bg3"])
                r.pack(fill="x", padx=20, pady=6)
                
                tk.Label(r, text=f"Period {slot['period']}",
                         bg=TH["bg3"], fg=TH["accent"], font=(FONT, 10, "bold"), width=10).pack(side="left", pady=12)
                
                info = tk.Frame(r, bg=TH["bg3"])
                info.pack(side="left", padx=16)
                tk.Label(info, text=slot.get("subject_name",""),
                         bg=TH["bg3"], fg=TH["text"], font=(FONT, 11, "bold")).pack(anchor="w")
                tk.Label(info, text=slot.get('class_name',''),
                         bg=TH["bg3"], fg=TH["muted"], font=(FONT, 9)).pack(anchor="w")

                # Check if marked
                is_marked = AttendanceRepo.is_marked(
                    slot.get("class_id"), str(date.today()), slot["period"])
                cnt = is_marked["cnt"] if is_marked else 0
                
                status_frame = tk.Frame(r, bg=TH["bg3"])
                status_frame.pack(side="right", padx=16)
                
                status_text = f"✅ Marked ({cnt})" if cnt > 0 else "⬜ Not marked"
                status_color = TH["green"] if cnt > 0 else TH["red"]
                tk.Label(status_frame, text=status_text, bg=TH["bg3"],
                         fg=status_color, font=(FONT, 10, "bold")).pack()
        else:
            tk.Label(sched, text="No classes scheduled for today.",
                     bg=TH["card"], fg=TH["muted"], font=(FONT, 11)).pack(pady=40)
        tk.Frame(sched, bg=TH["card"], height=12).pack()


class MarkAttendancePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app       = app
        self.att_vars  = {}
        self.students  = []
        self._build()

    def on_show(self): self._load_slots()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Mark Attendance",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)

        prof   = Session.profile()
        tid    = prof.get("teacher_id")
        slots  = TimetableRepo.get_for_teacher(tid)
        today  = date.today().strftime("%A")
        today_slots = [s for s in slots if s["day"] == today]

        self.slot_map  = {}
        slot_opts = []
        for s in today_slots:
            label = f"Period {s['period']} — {s.get('subject_name','')} ({s.get('class_name','')})"
            slot_opts.append(label)
            self.slot_map[label] = s

        tk.Label(ctrl, text="Period/Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.slot_var = tk.StringVar()
        self.slot_cb  = ttk.Combobox(ctrl, textvariable=self.slot_var,
                                      values=slot_opts, state="readonly",
                                      width=48, font=(FONT,10))
        if slot_opts: self.slot_cb.set(slot_opts[0])
        self.slot_cb.pack(side="left", padx=8)

        tk.Label(ctrl, text="Date:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.date_entry = Entry(ctrl)
        self.date_entry.insert(0, str(date.today()))
        self.date_entry.pack(side="left", padx=8, ipady=4)

        Button(ctrl, "Load Students", command=self._load_students,
               color=TH["accent"]).pack(side="left")

        self.already_lbl = tk.Label(self, text="", bg=TH["bg2"],
                                     fg=TH["yellow"], font=(FONT,10))
        self.already_lbl.pack(anchor="w", padx=24)

        # Quick mark row
        qrow = tk.Frame(self, bg=TH["bg2"])
        qrow.pack(fill="x", padx=24, pady=(4,0))
        Button(qrow, "✅ All Present", command=lambda: self._mark_all("Present"),
               color=TH["green"]).pack(side="left", padx=(0,8))
        Button(qrow, "❌ All Absent", command=lambda: self._mark_all("Absent"),
               color=TH["red"]).pack(side="left", padx=(0,8))

        # Student list
        self.student_frame = tk.Frame(self, bg=TH["bg2"])
        self.student_frame.pack(fill="both", expand=True, padx=24, pady=8)

        # Save button
        save_row = tk.Frame(self, bg=TH["bg2"])
        save_row.pack(fill="x", padx=24, pady=(0,12))
        self.save_msg = tk.Label(save_row, text="", bg=TH["bg2"],
                                  fg=TH["green"], font=(FONT,10))
        self.save_msg.pack(side="left")
        GreenButton(save_row, "💾 Save Attendance",
                    command=self._save).pack(side="right")

    def _load_slots(self):
        prof  = Session.profile()
        tid   = prof.get("teacher_id")
        slots = TimetableRepo.get_for_teacher(tid)
        today = date.today().strftime("%A")
        today_slots = [s for s in slots if s["day"] == today]
        self.slot_map = {}
        slot_opts     = []
        for s in today_slots:
            label = f"Period {s['period']} — {s.get('subject_name','')} ({s.get('class_name','')})"
            slot_opts.append(label)
            self.slot_map[label] = s
        self.slot_cb.config(values=slot_opts)
        if slot_opts: self.slot_cb.set(slot_opts[0])

    def _load_students(self):
        for w in self.student_frame.winfo_children(): w.destroy()
        self.att_vars = {}
        slot_label = self.slot_var.get()
        slot = self.slot_map.get(slot_label)
        if not slot:
            messagebox.showwarning("Select","Please select a period."); return

        att_date = self.date_entry.get().strip()
        cid      = slot.get("class_id")

        # Check already marked
        is_marked = AttendanceRepo.is_marked(cid, att_date, slot["period"])
        cnt = is_marked["cnt"] if is_marked else 0
        if cnt > 0:
            self.already_lbl.config(
                text=f"⚠  Attendance already marked for this period on {att_date}. You can overwrite.")
        else:
            self.already_lbl.config(text="")

        students = StudentRepo.get_by_class(cid)
        self.students = students

        # Get existing
        existing = {}
        if cnt > 0:
            rows = AttendanceRepo.get_for_class_date(cid, att_date, slot["period"])
            existing = {r["student_id"]: r["status"] for r in rows}

        # Header
        hdr = tk.Frame(self.student_frame, bg=TH["bg3"])
        hdr.pack(fill="x")
        for txt, w in [("Hall Ticket",100),("Name",200),("Present",90),("Absent",90),("Late",90)]:
            tk.Label(hdr, text=txt, bg=TH["bg3"], fg=TH["muted"],
                     font=(FONT,10,"bold"), width=w//8, anchor="w").pack(side="left", padx=8, pady=8)

        canvas = tk.Canvas(self.student_frame, bg=TH["bg2"], highlightthickness=0)
        vsb    = ttk.Scrollbar(self.student_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        inner = tk.Frame(canvas, bg=TH["bg2"])
        canvas.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        for i, s in enumerate(students):
            row_bg = TH["card"] if i%2==0 else TH["bg3"]
            row    = tk.Frame(inner, bg=row_bg)
            row.pack(fill="x")
            tk.Label(row, text=s["hall_ticket"], bg=row_bg, fg=TH["muted"],
                     font=(FONT,10), width=12, anchor="w").pack(side="left", padx=8, pady=8)
            tk.Label(row, text=s["name"], bg=row_bg, fg=TH["text"],
                     font=(FONT,11), width=24, anchor="w").pack(side="left")
            var = tk.StringVar(value=existing.get(s["id"], "Present"))
            self.att_vars[s["id"]] = var
            for status, color in [("Present",TH["green"]),("Absent",TH["red"]),("Late",TH["yellow"])]:
                tk.Radiobutton(row, text=status, variable=var, value=status,
                               bg=row_bg, fg=color, selectcolor=TH["bg3"],
                               activebackground=row_bg, font=(FONT,10)).pack(side="left", padx=12)

    def _mark_all(self, status):
        for var in self.att_vars.values():
            var.set(status)

    def _save(self):
        if not self.att_vars:
            messagebox.showwarning("Empty","Load students first."); return
        slot_label = self.slot_var.get()
        slot = self.slot_map.get(slot_label)
        if not slot: return
        att_date   = self.date_entry.get().strip()
        prof       = Session.profile()
        tid        = prof.get("teacher_id")
        sid_map    = slot.get("subject_id")
        p = a = l  = 0
        for student_id, var in self.att_vars.items():
            status = var.get()
            AttendanceRepo.mark(student_id, att_date, slot["period"],
                                sid_map, status, tid)
            if status=="Present": p+=1
            elif status=="Absent": a+=1
            else: l+=1
        self.save_msg.config(text=f"✅ Saved!  Present:{p}  Absent:{a}  Late:{l}")
        toast(self.winfo_toplevel(), f"Attendance saved — P:{p} A:{a} L:{l}")


class TeacherHistoryPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Attendance History",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)
        classes    = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        self.class_map = {c["class_name"]: c["id"] for c in classes}
        tk.Label(ctrl, text="Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.cls_var = tk.StringVar()
        cb = ttk.Combobox(ctrl, textvariable=self.cls_var,
                          values=class_opts, state="readonly", width=18, font=(FONT,10))
        if class_opts: cb.set(class_opts[0])
        cb.pack(side="left", padx=8)
        Button(ctrl, "Load", command=self._refresh, color=TH["accent"]).pack(side="left")

        cols  = ("name","hall_ticket","total","present","absent","late","percentage")
        heads = ("Name","Hall Ticket","Total","Present","Absent","Late","Attendance %")
        tf, self.tree = ScrollableTree(self, cols, heads, height=20)
        tf.pack(fill="both", expand=True, padx=24, pady=(0,12))

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        cls = self.cls_var.get()
        if not cls: return
        cid  = self.class_map.get(cls)
        rows = AttendanceRepo.get_class_summary(cid)
        for r in rows:
            pct = r.get("percentage") or 0
            tag = "low" if float(pct) < 75 else "good"
            self.tree.insert("","end", tags=(tag,), values=(
                r["name"], r["hall_ticket"],
                r["total"], r["present"], r["absent"], r["late"],
                f"{pct}%"))


class TeacherTimetablePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   My Timetable",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")
        self.grid_frame = tk.Frame(self, bg=TH["bg2"])
        self.grid_frame.pack(fill="both", expand=True, padx=24, pady=16)

    def _refresh(self):
        for w in self.grid_frame.winfo_children(): w.destroy()
        tid   = Session.profile().get("teacher_id")
        slots = TimetableRepo.get_for_teacher(tid)
        tt    = {}
        for s in slots: tt.setdefault(s["day"],{})[s["period"]] = s

        days = TimetableRepo.DAYS
        periods = TimetableRepo.PERIODS
        today = date.today().strftime("%A")

        hdr = tk.Frame(self.grid_frame, bg=TH["bg3"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Period", bg=TH["bg3"], fg=TH["muted"],
                 font=(FONT,10,"bold"), width=8).grid(row=0,column=0,padx=2,pady=8)
        for j, day in enumerate(days):
            col = TH["accent"] if day==today else TH["muted"]
            tk.Label(hdr, text=day, bg=TH["bg3"], fg=col,
                     font=(FONT,10,"bold"), width=18).grid(row=0,column=j+1,padx=2,pady=8)

        for i, period in enumerate(periods):
            row_bg = TH["card"] if i%2==0 else TH["bg3"]
            rf = tk.Frame(self.grid_frame, bg=row_bg)
            rf.pack(fill="x", pady=1)
            tk.Label(rf, text=f"P{period}", bg=row_bg, fg=TH["muted"],
                     font=(FONT,10,"bold"), width=8).grid(row=0,column=0,padx=2,pady=8)
            for j, day in enumerate(days):
                slot  = tt.get(day,{}).get(period,{})
                sub   = slot.get("subject_name","—")
                cls   = slot.get("class_name","")
                cell_bg = TH["accent2"] if slot and day==today else row_bg
                cell  = tk.Frame(rf, bg=cell_bg)
                cell.grid(row=0,column=j+1,padx=4,pady=4)
                tk.Label(cell, text=sub, bg=cell_bg, fg=TH["text"],
                         font=(FONT,10,"bold"), width=16).pack()
                tk.Label(cell, text=cls, bg=cell_bg, fg=TH["muted"],
                         font=(FONT,8)).pack()


class TeacherReportsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   Attendance Reports",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")

        ctrl = tk.Frame(self, bg=TH["bg2"])
        ctrl.pack(fill="x", padx=24, pady=10)
        classes = ClassRepo.get_all()
        class_opts = [c["class_name"] for c in classes]
        self.class_map = {c["class_name"]: c["id"] for c in classes}
        tk.Label(ctrl, text="Class:", bg=TH["bg2"], fg=TH["muted"], font=(FONT,10)).pack(side="left")
        self.cls_var = tk.StringVar()
        cb = ttk.Combobox(ctrl, textvariable=self.cls_var,
                          values=class_opts, state="readonly", width=18, font=(FONT,10))
        if class_opts: cb.set(class_opts[0])
        cb.pack(side="left", padx=8)
        Button(ctrl, "Generate", command=self._refresh, color=TH["accent"]).pack(side="left")

        self.chart_area = tk.Frame(self, bg=TH["bg2"])
        self.chart_area.pack(fill="both", expand=True, padx=24)

    def _refresh(self):
        for w in self.chart_area.winfo_children(): w.destroy()
        cls = self.cls_var.get()
        if not cls: return
        cid  = self.class_map.get(cls)
        data = AttendanceRepo.get_class_summary(cid)
        total_p = sum(int(d.get("present") or 0) for d in data)
        total_a = sum(int(d.get("absent")  or 0) for d in data)
        total_l = sum(int(d.get("late")    or 0) for d in data)

        row = tk.Frame(self.chart_area, bg=TH["bg2"])
        row.pack(fill="x", pady=10)
        c1 = Card(row); c1.pack(side="left", fill="both", expand=True, padx=(0,8))
        tk.Label(c1, text="Student Attendance %", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w",padx=10,pady=(8,0))
        w1 = attendance_bar_chart(c1, data)
        w1.pack(padx=6, pady=(0,8))

        c2 = Card(row); c2.pack(side="left", fill="both", expand=True)
        tk.Label(c2, text="Distribution", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w",padx=10,pady=(8,0))
        w2 = pie_chart(c2, total_p, total_a, total_l)
        w2.pack(padx=6, pady=(0,8))


class TeacherProfilePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): pass

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   My Profile",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")

        prof   = Session.profile()
        center = tk.Frame(self, bg=TH["bg2"])
        center.place(relx=0.5, rely=0.4, anchor="center")
        card   = Card(center)
        card.pack(ipadx=40, ipady=20)
        tk.Label(card, text="👨‍🏫", bg=TH["card"],
                 font=("Segoe UI Emoji",56)).pack(pady=(20,8))
        tk.Label(card, text=prof.get("name") or "", bg=TH["card"],
                 fg=TH["text"], font=(FONT,18, "bold")).pack()
        tk.Label(card, text=f"Employee ID: {prof.get('emp_id') or ''}",
                 bg=TH["card"], fg=TH["accent"], font=(FONT,11)).pack(pady=(4,0))
        tk.Label(card, text=prof.get("subject_name") or "", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10)).pack(pady=(2,20))
        tk.Frame(card, bg=TH["border"], height=1).pack(fill="x", padx=20)
        for lbl, val in [("Contact", prof.get("contact","")),
                          ("Role","Faculty Member"),
                          ("College","Greenfield College")]:
            r = tk.Frame(card, bg=TH["card"]); r.pack(fill="x", padx=24, pady=4)
            tk.Label(r, text=lbl+":", bg=TH["card"], fg=TH["muted"],
                     font=(FONT,10), width=12, anchor="w").pack(side="left")
            tk.Label(r, text=val, bg=TH["card"], fg=TH["text"],
                     font=(FONT,10)).pack(side="left")


class TeacherApp(tk.Frame):
    def __init__(self, parent, on_logout):
        super().__init__(parent, bg=TH["bg2"])
        self.on_logout = on_logout
        self.pages     = {}
        self._build()
        self.nav("dashboard")

    def _build(self):
        self.sidebar = TeacherSidebar(self, self.nav, self._logout)
        self.sidebar.pack(side="left", fill="y")
        self.content = tk.Frame(self, bg=TH["bg2"])
        self.content.pack(side="left", fill="both", expand=True)
        self.pages = {
            "dashboard":  TeacherDashboard(self.content, self),
            "attendance": MarkAttendancePage(self.content, self),
            "history":    TeacherHistoryPage(self.content, self),
            "timetable":  TeacherTimetablePage(self.content, self),
            "reports":    TeacherReportsPage(self.content, self),
            "profile":    TeacherProfilePage(self.content, self),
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
