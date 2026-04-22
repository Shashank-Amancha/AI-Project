"""
main.py  —  CollegeAMS Entry Point (SQLite version)
No MySQL needed — uses college_ams.db created automatically on first run.
"""
import tkinter as tk
from tkinter import messagebox
import sys

from components.widgets      import configure_ttk_style, TH
from core.database           import init_db, Session
from pages.welcome           import WelcomeScreen, AdminLoginPage, TeacherLoginPage, StudentLoginPage
from pages.admin_dashboard   import AdminApp
from pages.teacher_dashboard import TeacherApp
from pages.student_dashboard import StudentApp


class CollegeAMS(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Greenfield College — Attendance Management System")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(bg=TH["bg"])
        try:
            init_db()
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to initialize database:\n{e}")
            sys.exit(1)
        configure_ttk_style()
        self.user = None
        self._current_frame = None
        self._show_welcome()

    def _switch(self, frame_class, *args):
        if self._current_frame:
            self._current_frame.destroy()
        try:
            self._current_frame = frame_class(*args)
            self._current_frame.pack(fill="both", expand=True)
            self.update_idletasks()
        except Exception as e:
            messagebox.showerror("System Error", f"Failed to load component {frame_class.__name__}:\n{e}")
            self._show_welcome()

    def _show_welcome(self):
        self._switch(WelcomeScreen, self, self._on_role_select)

    def _on_role_select(self, role):
        pages = {
            "admin":   AdminLoginPage,
            "teacher": TeacherLoginPage,
            "student": StudentLoginPage,
        }
        cls = pages.get(role)
        if cls:
            self._switch(cls, self, self._on_login_success, self._show_welcome)

    def _on_login_success(self, role):
        apps = {
            "admin":   AdminApp,
            "teacher": TeacherApp,
            "student": StudentApp,
        }
        cls = apps.get(role)
        if cls:
            self._switch(cls, self, self._on_logout)

    def _on_logout(self):
        self._show_welcome()


if __name__ == "__main__":
    app = CollegeAMS()
    app.mainloop()
