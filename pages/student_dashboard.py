"""
pages/student_dashboard.py  —  Full student portal
"""
import tkinter as tk
from tkinter import ttk
from datetime import date, datetime
from components.widgets import *
from components.charts  import pie_chart, line_chart, attendance_bar_chart
from core.database import (AttendanceRepo, TimetableRepo, Session, Database)


class StudentSidebar(tk.Frame):
    ITEMS = [
        ("dashboard",  "📊  Dashboard"),
        ("attendance", "📅  My Attendance"),
        ("timetable",  "🗓  Timetable"),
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
        tk.Label(brand, text=prof.get("name") or "Student", bg=TH["bg"],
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


class StudentDashboard(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app

    def on_show(self):
        for w in self.winfo_children(): w.destroy()
        self._build()

    def _build(self):
        prof  = Session.profile()
        sid   = prof.get("student_id")
        if not sid:
            tk.Label(self, text="Session error. Please login again.",
                     bg=TH["bg2"], fg=TH["red"], font=(FONT, 14)).pack(pady=100)
            return
        summ  = AttendanceRepo.get_student_summary(sid)
        today = date.today()

        # Header / Topbar
        topbar = tk.Frame(self, bg=TH["bg2"], height=80)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        
        header_inner = tk.Frame(topbar, bg=TH["bg2"])
        header_inner.pack(fill="both", expand=True, padx=32)
        
        title_frame = tk.Frame(header_inner, bg=TH["bg2"])
        title_frame.pack(side="left", pady=18)
        tk.Label(title_frame, text=f"Welcome, {prof.get('name') or ''}",
                 bg=TH["bg2"], fg=TH["text"], font=(FONT, 18, "bold")).pack(anchor="w")
        tk.Label(title_frame, text=today.strftime('%A, %d %B %Y'),
                 bg=TH["bg2"], fg=TH["muted"], font=(FONT, 10)).pack(anchor="w")
        
        user_info = tk.Frame(header_inner, bg=TH["bg2"])
        user_info.pack(side="right", pady=20)
        tk.Label(user_info, text=prof.get("class_name") or "Student", bg=TH["bg2"], 
                 fg=TH["text"], font=(FONT, 10, "bold")).pack(side="right")
        tk.Label(user_info, text="Student Portal   ", bg=TH["bg2"], 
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

        # Attendance alert
        pct = summ["percentage"]
        if summ["total"] > 0 and pct < 75:
            alert = tk.Frame(pad, bg="#2d1010",
                             highlightbackground=TH["red"], highlightthickness=1)
            alert.pack(fill="x", pady=(0,24))
            tk.Label(alert, text=f"  ⚠  Attendance Alert: Your current attendance is {pct}% — below the required 75% threshold.",
                     bg="#2d1010", fg=TH["red"], font=(FONT, 11, "bold")).pack(padx=16, pady=12)

        # Stats Row
        srow = tk.Frame(pad, bg=TH["bg2"])
        srow.pack(fill="x", pady=(0, 32))
        pct_color = TH["red"] if pct < 75 else TH["green"]
        for i,(title,val,icon,color) in enumerate([
            ("Current Attendance", f"{pct}%",       "📈", pct_color),
            ("Classes Attended",   summ["present"]+summ["late"],"✅",TH["green"]),
            ("Classes Missed",     summ["absent"],   "❌", TH["red"]),
            ("Total Sessions",     summ["total"],    "📋", TH["accent"]),
        ]):
            c = StatCard(srow, title, val, icon, color)
            c.grid(row=0, column=i, padx=8, sticky="ew")
            srow.columnconfigure(i, weight=1)

        # Charts Grid
        grid = tk.Frame(pad, bg=TH["bg2"])
        grid.pack(fill="x", pady=(0, 24))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=2)

        # Left Column: Distribution
        dist_card = Card(grid)
        dist_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(dist_card, text="Attendance Overview", bg=TH["card"],
                 fg=TH["text"], font=(FONT, 12, "bold")).pack(anchor="w", padx=20, pady=(18, 0))
        w1 = pie_chart(dist_card, summ["present"], summ["absent"], summ["late"])
        w1.pack(padx=12, pady=(10, 16), fill="both", expand=True)

        # Right Column: Trend
        trend_card = Card(grid)
        trend_card.grid(row=0, column=1, sticky="nsew")
        tk.Label(trend_card, text="Monthly Performance Trend", bg=TH["card"],
                 fg=TH["text"], font=(FONT, 12, "bold")).pack(anchor="w", padx=20, pady=(18, 0))
        trend = AttendanceRepo.get_monthly_trend(sid, today.year, today.month)
        w2 = line_chart(trend_card, trend, "")
        w2.pack(padx=12, pady=(10, 16), fill="both", expand=True)

        # Today's Timetable
        cid   = prof.get("class_id")
        slots = TimetableRepo.get_for_class(cid) if cid else []
        today_slots = [s for s in slots if s["day"] == today.strftime("%A")]

        tt_card = Card(pad)
        tt_card.pack(fill="x", pady=(8, 16))
        
        header = tk.Frame(tt_card, bg=TH["card"])
        header.pack(fill="x", padx=24, pady=(20, 16))
        tk.Label(header, text=f"🗓  Today's Timetable ({today.strftime('%A')})",
                 bg=TH["card"], fg=TH["text"], font=(FONT, 14, "bold")).pack(side="left")
        
        if today_slots:
            for s in today_slots:
                r = tk.Frame(tt_card, bg=TH["bg3"])
                r.pack(fill="x", padx=20, pady=6)
                
                tk.Label(r, text=f"Period {s['period']}", bg=TH["bg3"],
                         fg=TH["accent"], font=(FONT, 10, "bold"), width=10).pack(side="left", pady=12)
                
                info = tk.Frame(r, bg=TH["bg3"])
                info.pack(side="left", padx=16)
                tk.Label(info, text=s.get("subject_name",""), bg=TH["bg3"],
                         fg=TH["text"], font=(FONT, 11, "bold")).pack(anchor="w")
                tk.Label(info, text=f"{s.get('teacher_name','')} • Faculty ID: {s.get('emp_id','')}",
                         bg=TH["bg3"], fg=TH["muted"], font=(FONT, 9)).pack(anchor="w")
        else:
            tk.Label(tt_card, text="No classes scheduled for today.", bg=TH["card"],
                     fg=TH["muted"], font=(FONT, 11)).pack(pady=40)
        tk.Frame(tt_card, bg=TH["card"], height=12).pack()


class StudentAttendancePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   My Attendance Records",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")

        cols  = ("date","period","subject","status")
        heads = ("Date","Period","Subject","Status")
        tf, self.tree = ScrollableTree(self, cols, heads, height=22)
        tf.pack(fill="both", expand=True, padx=24, pady=16)
        self.tree.column("date",    width=120)
        self.tree.column("period",  width=80)
        self.tree.column("subject", width=200)
        self.tree.column("status",  width=100)

    def _refresh(self):
        self.tree.delete(*self.tree.get_children())
        sid  = Session.profile().get("student_id")
        if not sid: return
        rows = AttendanceRepo.get_recent_for_student(sid)
        status_tags = {"Present":"good","Absent":"low","Late":"odd"}
        for r in rows:
            tag = status_tags.get(r["status"],"even")
            self.tree.insert("","end", tags=(tag,), values=(
                str(r["date"]), r["period"],
                r.get("subject_name") or "", r["status"]))


class StudentTimetablePage(tk.Frame):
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
        cid   = Session.profile().get("class_id")
        if not cid:
            tk.Label(self.grid_frame, text="No class assigned. Please contact admin.",
                     bg=TH["bg2"], fg=TH["muted"], font=(FONT, 12)).pack(pady=40)
            return
        slots = TimetableRepo.get_for_class(cid)
        tt    = {}
        for s in slots: tt.setdefault(s["day"],{})[s["period"]] = s
        days    = TimetableRepo.DAYS
        periods = TimetableRepo.PERIODS
        today   = date.today().strftime("%A")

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
                slot    = tt.get(day,{}).get(period,{})
                sub     = slot.get("subject_name","—")
                teacher = slot.get("teacher_name","")
                cell_bg = TH["accent2"] if slot and day==today else row_bg
                cell    = tk.Frame(rf, bg=cell_bg)
                cell.grid(row=0,column=j+1,padx=4,pady=4)
                tk.Label(cell, text=sub, bg=cell_bg, fg=TH["text"],
                         font=(FONT,10,"bold"), width=16).pack()
                tk.Label(cell, text=teacher[:16] if teacher else "", bg=cell_bg,
                         fg=TH["muted"], font=(FONT,8)).pack()


class StudentReportsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=TH["bg2"])
        self.app = app
        self._build()

    def on_show(self): self._refresh()

    def _build(self):
        topbar = tk.Frame(self, bg=TH["bg"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        tk.Label(topbar, text="   My Attendance Report",
                 bg=TH["bg"], fg=TH["text"], font=(FONT,13,"bold")).pack(side="left")
        self.chart_area = tk.Frame(self, bg=TH["bg2"])
        self.chart_area.pack(fill="both", expand=True, padx=24, pady=16)

    def _refresh(self):
        for w in self.chart_area.winfo_children(): w.destroy()
        prof  = Session.profile()
        sid   = prof.get("student_id")
        if not sid: return
        summ  = AttendanceRepo.get_student_summary(sid)
        today = date.today()
        trend = AttendanceRepo.get_monthly_trend(sid, today.year, today.month)

        row = tk.Frame(self.chart_area, bg=TH["bg2"])
        row.pack(fill="x", pady=10)
        c1 = Card(row); c1.pack(side="left", fill="both", expand=True, padx=(0,8))
        tk.Label(c1, text="Attendance Breakdown", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w",padx=10,pady=(8,0))
        w1 = pie_chart(c1, summ["present"], summ["absent"], summ["late"])
        w1.pack(padx=6, pady=(0,8))

        c2 = Card(row); c2.pack(side="left", fill="both", expand=True)
        tk.Label(c2, text="Monthly Trend", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10,"bold")).pack(anchor="w",padx=10,pady=(8,0))
        w2 = line_chart(c2, trend)
        w2.pack(padx=6, pady=(0,8))


class StudentProfilePage(tk.Frame):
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
        center.place(relx=0.5, rely=0.42, anchor="center")
        card   = Card(center)
        card.pack(ipadx=40, ipady=20)
        tk.Label(card, text="👨‍🎓", bg=TH["card"],
                 font=("Segoe UI Emoji",56)).pack(pady=(20,8))
        tk.Label(card, text=prof.get("name") or "", bg=TH["card"],
                 fg=TH["text"], font=(FONT,18, "bold")).pack()
        tk.Label(card, text=f"Hall Ticket: {prof.get('hall_ticket') or ''}",
                 bg=TH["card"], fg=TH["accent"], font=(FONT,11)).pack(pady=(4,0))
        tk.Label(card, text=prof.get("class_name") or "", bg=TH["card"],
                 fg=TH["muted"], font=(FONT,10)).pack(pady=(2,20))
        tk.Frame(card, bg=TH["border"], height=1).pack(fill="x", padx=20)
        for lbl, val in [("Contact", prof.get("contact","")),
                          ("Date of Birth", str(prof.get("dob",""))),
                          ("College","Greenfield College")]:
            r = tk.Frame(card, bg=TH["card"]); r.pack(fill="x", padx=24, pady=4)
            tk.Label(r, text=lbl+":", bg=TH["card"], fg=TH["muted"],
                     font=(FONT,10), width=14, anchor="w").pack(side="left")
            tk.Label(r, text=str(val), bg=TH["card"], fg=TH["text"],
                     font=(FONT,10)).pack(side="left")


class StudentApp(tk.Frame):
    def __init__(self, parent, on_logout):
        super().__init__(parent, bg=TH["bg2"])
        self.on_logout = on_logout
        self.pages     = {}
        self._build()
        self.nav("dashboard")

    def _build(self):
        try:
            self.sidebar = StudentSidebar(self, self.nav, self._logout)
            self.sidebar.pack(side="left", fill="y")
            self.content = tk.Frame(self, bg=TH["bg2"])
            self.content.pack(side="left", fill="both", expand=True)
            self.pages = {
                "dashboard":  StudentDashboard(self.content, self),
                "attendance": StudentAttendancePage(self.content, self),
                "timetable":  StudentTimetablePage(self.content, self),
                "reports":    StudentReportsPage(self.content, self),
                "profile":    StudentProfilePage(self.content, self),
            }
        except Exception as e:
            messagebox.showerror("UI Error", f"Failed to initialize Student Dashboard components:\n{e}")
            raise e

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
