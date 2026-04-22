"""
pages/welcome.py  —  Welcome screen + Login pages (Windows/Anaconda compatible)
"""
import tkinter as tk
from tkinter import messagebox
import random, string
from components.widgets import *
from core.database import AuthRepo, Session


# ── CAPTCHA Utility ───────────────────────────────────────
class Captcha:
    def __init__(self):
        self.code = ""
        self.refresh()

    def refresh(self):
        self.code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))

    def verify(self, user_input):
        return user_input.upper() == self.code.upper()


# ── Welcome Screen ────────────────────────────────────────
class WelcomeScreen(tk.Frame):
    def __init__(self, parent, on_select):
        super().__init__(parent, bg=TH["bg"])
        self.on_select = on_select
        self._build()

    def _build(self):
        # Left branding panel (Hero Section)
        left = tk.Frame(self, bg=TH["bg"], width=460)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        # Content Container for left panel
        left_inner = tk.Frame(left, bg=TH["bg"])
        left_inner.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(left_inner, text="🎓", bg=TH["bg"],
                 font=("Segoe UI Emoji", 64)).pack()
        tk.Label(left_inner, text="GREENFIELD", bg=TH["bg"],
                 fg=TH["accent"], font=(FONT, 32, "bold")).pack(pady=(16, 0))
        tk.Label(left_inner, text="COLLEGE OF ARTS & SCIENCE", bg=TH["bg"],
                 fg=TH["muted"], font=(FONT, 11, "bold")).pack()
        
        tk.Frame(left_inner, bg=TH["border"], height=1, width=300).pack(pady=32)
        
        tk.Label(left_inner, text="Attendance Management System",
                 bg=TH["bg"], fg=TH["text"],
                 font=(FONT, 14, "bold")).pack()
        tk.Label(left_inner, text="Secure Portal  •  v2.1  •  2025-26",
                 bg=TH["bg"], fg=TH["muted2"],
                 font=(FONT, 10)).pack(pady=(6, 0))

        # Stats indicator
        stats_frame = tk.Frame(left_inner, bg=TH["bg"])
        stats_frame.pack(pady=(40, 0))
        for stat, val in [("Active Classes", "12"), ("Total Students", "450+"), ("Faculty", "24")]:
            row = tk.Frame(stats_frame, bg=TH["bg"])
            row.pack(fill="x", pady=4)
            tk.Label(row, text=stat, bg=TH["bg"], fg=TH["muted"],
                     font=(FONT, 10), width=15, anchor="e").pack(side="left", padx=(0, 10))
            tk.Label(row, text=val, bg=TH["bg"], fg=TH["accent"],
                     font=(FONT, 10, "bold")).pack(side="left")

        # Right role-selection panel
        right = tk.Frame(self, bg=TH["bg2"])
        right.pack(side="right", fill="both", expand=True)

        center = tk.Frame(right, bg=TH["bg2"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="COLLEGE PORTAL", bg=TH["bg2"],
                 fg=TH["text"], font=(FONT, 24, "bold")).pack(pady=(0, 8))
        tk.Label(center, text="Welcome back! Please select your role to continue.",
                 bg=TH["bg2"], fg=TH["muted"],
                 font=(FONT, 12)).pack(pady=(0, 48))

        # Role Cards Container
        cards_container = tk.Frame(center, bg=TH["bg2"])
        cards_container.pack()

        for label, role, color, desc, icon in [
            ("Admin Login",    "admin",   TH["yellow"], "System & User Management", "🛠"),
            ("Teacher Login",  "teacher", TH["accent"], "Attendance & Course Tracking", "📖"),
            ("Student Login",  "student", TH["green"],  "View Attendance & Reports", "👤"),
        ]:
            self._role_card(cards_container, label, role, color, desc, icon)

        tk.Frame(center, bg=TH["bg2"], height=40).pack()
        tk.Label(center, text="© 2026 Greenfield College. All rights reserved.",
                 bg=TH["bg2"], fg=TH["muted2"], font=(FONT, 9)).pack()

    def _role_card(self, parent, label, role, color, desc, icon):
        card = tk.Frame(parent, bg=TH["card"],
                        highlightbackground=TH["border"],
                        highlightthickness=1, cursor="hand2",
                        width=400)
        card.pack(fill="x", pady=10)
        card.pack_propagate(False)
        card.config(height=90)

        # Color strip on left
        strip = tk.Frame(card, bg=color, width=4)
        strip.pack(side="left", fill="y")

        inner = tk.Frame(card, bg=TH["card"])
        inner.pack(side="left", fill="both", expand=True, padx=24, pady=16)

        # Title and Icon
        title_row = tk.Frame(inner, bg=TH["card"])
        title_row.pack(fill="x", anchor="w")
        
        tk.Label(title_row, text=icon, bg=TH["card"], fg=color,
                 font=(FONT, 14)).pack(side="left", padx=(0, 10))
        tk.Label(title_row, text=label, bg=TH["card"], fg=TH["text"],
                 font=(FONT, 14, "bold")).pack(side="left")
        
        tk.Label(inner, text=desc, bg=TH["card"], fg=TH["muted"],
                 font=(FONT, 10)).pack(anchor="w", pady=(2, 0), padx=(32, 0))

        arrow = tk.Label(card, text="→", bg=TH["card"],
                         fg=TH["muted2"], font=(FONT, 18, "bold"))
        arrow.pack(side="right", padx=24)

        def on_enter(e):
            card.config(highlightbackground=color, bg=TH["bg3"])
            inner.config(bg=TH["bg3"])
            for child in inner.winfo_children():
                if isinstance(child, tk.Frame): child.config(bg=TH["bg3"])
                child.config(bg=TH["bg3"])
            arrow.config(fg=color, bg=TH["bg3"])
        
        def on_leave(e):
            card.config(highlightbackground=TH["border"], bg=TH["card"])
            inner.config(bg=TH["card"])
            for child in inner.winfo_children():
                if isinstance(child, tk.Frame): child.config(bg=TH["card"])
                child.config(bg=TH["card"])
            arrow.config(fg=TH["muted2"], bg=TH["card"])

        def on_click(e):
            self.on_select(role)

        # Bind events to all components
        for w in [card, inner, strip, arrow, title_row]:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", on_click)
        for child in inner.winfo_children():
            child.bind("<Button-1>", on_click)
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)


# ── Base Login Page ───────────────────────────────────────
class BaseLoginPage(tk.Frame):
    def __init__(self, parent, role_label, id_label, on_login, on_back):
        super().__init__(parent, bg=TH["bg"])
        self.on_login = on_login
        self.on_back  = on_back
        self.captcha  = Captcha()
        self._build(role_label, id_label)

    def _build(self, role_label, id_label):
        # Back button bar
        bar = tk.Frame(self, bg=TH["bg"], height=64)
        bar.pack(fill="x")
        tk.Button(bar, text="←  Back to Portal", bg=TH["bg"],
                  fg=TH["muted"], relief="flat", cursor="hand2",
                  font=(FONT, 11), activebackground=TH["bg"],
                  activeforeground=TH["text"],
                  command=self.on_back).pack(side="left", padx=32, pady=16)

        # Centered login card
        outer = tk.Frame(self, bg=TH["bg"])
        outer.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(outer, bg=TH["card"],
                        highlightbackground=TH["border"],
                        highlightthickness=1)
        card.pack()

        # Accent top strip
        tk.Frame(card, bg=TH["accent"], height=4).pack(fill="x")

        body = tk.Frame(card, bg=TH["card"])
        body.pack(padx=56, pady=48)

        tk.Label(body, text="SECURE SIGN IN", bg=TH["card"],
                 fg=TH["accent"], font=(FONT, 10, "bold")).pack()
        tk.Label(body, text=role_label, bg=TH["card"],
                 fg=TH["text"], font=(FONT, 22, "bold")).pack(pady=(8, 4))
        tk.Label(body, text="Greenfield College AMS Portal",
                 bg=TH["card"], fg=TH["muted"], font=(FONT, 10)).pack()

        tk.Frame(body, bg=TH["border"], height=1).pack(fill="x", pady=28)

        # ID field
        tk.Label(body, text=id_label, bg=TH["card"],
                 fg=TH["muted"], font=(FONT, 10, "bold"), anchor="w").pack(fill="x")
        self.id_entry = Entry(body)
        self.id_entry.pack(fill="x", ipady=8, pady=(6, 18))

        # Password field
        tk.Label(body, text="Password", bg=TH["card"],
                 fg=TH["muted"], font=(FONT, 10, "bold"), anchor="w").pack(fill="x")
        self.pw_entry = Entry(body, show="•")
        self.pw_entry.pack(fill="x", ipady=8, pady=(6, 24))

        # CAPTCHA section
        tk.Label(body, text="Security Verification",
                 bg=TH["card"], fg=TH["muted"],
                 font=(FONT, 10, "bold")).pack(anchor="w")

        cap_box = tk.Frame(body, bg=TH["bg3"],
                           highlightbackground=TH["border"],
                           highlightthickness=1)
        cap_box.pack(fill="x", pady=(8, 12))

        cap_inner = tk.Frame(cap_box, bg=TH["bg3"])
        cap_inner.pack(fill="x", padx=16, pady=12)

        self.cap_label = tk.Label(
            cap_inner,
            text=" ".join(list(self.captcha.code)),
            bg=TH["bg3"], fg=TH["accent"],
            font=("Consolas", 22, "bold"))
        self.cap_label.pack(side="left")

        tk.Button(cap_inner, text="Refresh", bg=TH["bg3"],
                  fg=TH["muted"], relief="flat", cursor="hand2",
                  font=(FONT, 10), activebackground=TH["bg3"],
                  activeforeground=TH["text"],
                  command=self._refresh_captcha).pack(side="right")

        self.cap_entry = Entry(body)
        self.cap_entry.insert(0, "Enter code here...")
        self.cap_entry.config(fg=TH["muted2"])
        self.cap_entry.pack(fill="x", ipady=8, pady=(0, 24))
        
        def on_cap_click(e):
            if self.cap_entry.get() == "Enter code here...":
                self.cap_entry.delete(0, "end")
                self.cap_entry.config(fg=TH["text"])
        self.cap_entry.bind("<FocusIn>", on_cap_click)

        # Error label
        self.err_label = tk.Label(body, text="", bg=TH["card"],
                                   fg=TH["red"], font=(FONT, 10))
        self.err_label.pack(pady=(0, 12))

        # Login button
        self.login_btn = Button(
            body, text="Sign In to Dashboard", 
            command=self._attempt_login,
            font=(FONT, 12, "bold"))
        self.login_btn.pack(fill="x", ipady=4)

        self.pw_entry.bind("<Return>", lambda e: self._attempt_login())
        self.cap_entry.bind("<Return>", lambda e: self._attempt_login())

        # Footer hint
        tk.Frame(body, bg=TH["border"], height=1).pack(fill="x", pady=(32, 16))
        self.hint_label = tk.Label(body, text="", bg=TH["card"],
                                    fg=TH["muted2"], font=(FONT, 9),
                                    justify="center")
        self.hint_label.pack(fill="x")
        self._set_hints()

    def _set_hints(self):
        pass

    def _refresh_captcha(self):
        self.captcha.refresh()
        self.cap_label.config(text="  ".join(list(self.captcha.code)))
        self.cap_entry.delete(0, "end")

    def _attempt_login(self):
        uid = self.id_entry.get().strip()
        pw  = self.pw_entry.get().strip()
        cap = self.cap_entry.get().strip()

        if not uid or not pw:
            self.err_label.config(text="Please fill in all fields.")
            return
        if not self.captcha.verify(cap):
            self.err_label.config(text="Incorrect CAPTCHA. Please try again.")
            self._refresh_captcha()
            return

        self.login_btn.config(text="Signing in...", state="disabled")
        self.after(80, lambda: self._do_login(uid, pw))

    def _do_login(self, uid, pw):
        raise NotImplementedError

    def _reset_btn(self):
        self.login_btn.config(text="Sign In", state="normal")


# ── Admin Login ───────────────────────────────────────────
class AdminLoginPage(BaseLoginPage):
    def __init__(self, parent, on_login, on_back):
        super().__init__(parent, "Admin Login", "Username",
                         on_login, on_back)

    def _set_hints(self):
        self.hint_label.config(text="Default credentials:  admin  /  admin123")

    def _do_login(self, uid, pw):
        row = AuthRepo.login_admin(uid, pw)
        if row:
            Session.login(row["id"], row["username"], "admin", {})
            self.on_login("admin")
        else:
            self.err_label.config(text="Invalid username or password.")
            self._reset_btn()
            self._refresh_captcha()


# ── Teacher Login ─────────────────────────────────────────
class TeacherLoginPage(BaseLoginPage):
    def __init__(self, parent, on_login, on_back):
        super().__init__(parent, "Teacher Login", "Employee ID",
                         on_login, on_back)

    def _set_hints(self):
        self.hint_label.config(
            text="Employee ID: T001 to T008\nPassword:    teach123")

    def _do_login(self, uid, pw):
        row = AuthRepo.login_teacher(uid, pw)
        if row:
            Session.login(row["id"], row["username"], "teacher", row)
            self.on_login("teacher")
        else:
            self.err_label.config(text="Invalid Employee ID or password.")
            self._reset_btn()
            self._refresh_captcha()


# ── Student Login ─────────────────────────────────────────
class StudentLoginPage(BaseLoginPage):
    def __init__(self, parent, on_login, on_back):
        super().__init__(parent, "Student Login", "Hall Ticket Number",
                         on_login, on_back)

    def _set_hints(self):
        self.hint_label.config(
            text="Hall Ticket: HT001 to HT030\nPassword:    pass123")

    def _do_login(self, uid, pw):
        row = AuthRepo.login_student(uid, pw)
        if row:
            Session.login(row["id"], row["username"], "student", row)
            self.on_login("student")
        else:
            self.err_label.config(text="Invalid Hall Ticket or password.")
            self._reset_btn()
            self._refresh_captcha()
