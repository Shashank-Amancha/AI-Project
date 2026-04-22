"""
components/widgets.py  —  Reusable UI components
"""
import tkinter as tk
from tkinter import ttk, messagebox
import random, string

# ── Theme ─────────────────────────────────────────────────
TH = {
    "bg":       "#0b0e14", # Deepest background
    "bg2":      "#12151c", # Main surface
    "bg3":      "#1a1d26", # Subtle input/hover surface
    "card":     "#1e222d", # Card background
    "border":   "#2d3341", # Soft border
    "accent":   "#4f46e5", # Modern Indigo primary
    "accent2":  "#6366f1", # Lighter Indigo for hover
    "green":    "#10b981", # Emerald success
    "red":      "#ef4444", # Rose error
    "yellow":   "#f59e0b", # Amber warning
    "purple":   "#8b5cf6", # Violet accent
    "text":     "#f1f5f9", # Off-white text
    "muted":    "#94a3b8", # Slate muted text
    "muted2":   "#475569", # Darker muted text
    "white":    "#ffffff",
}

FONT       = "Segoe UI"
FONT_BOLD  = ("Segoe UI", 11, "bold")
FONT_TITLE = ("Segoe UI", 24, "bold")
FONT_SUB   = ("Segoe UI", 12)
FONT_SMALL = ("Segoe UI", 9)


def configure_ttk_style():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(".",
        background=TH["bg2"], foreground=TH["text"],
        fieldbackground=TH["bg3"], font=(FONT, 10))
    style.configure("Treeview",
        background=TH["card"], foreground=TH["text"],
        rowheight=38, fieldbackground=TH["card"],
        borderwidth=0, font=(FONT, 10))
    style.configure("Treeview.Heading",
        background=TH["bg3"], foreground=TH["muted"],
        font=(FONT, 10, "bold"), borderwidth=0, relief="flat")
    style.map("Treeview",
        background=[("selected", TH["accent"])],
        foreground=[("selected", TH["white"])])
    style.configure("Vertical.TScrollbar",
        background=TH["bg3"], troughcolor=TH["bg2"],
        borderwidth=0, arrowcolor=TH["muted"])
    style.configure("TCombobox",
        background=TH["bg3"], foreground=TH["text"],
        fieldbackground=TH["bg3"], borderwidth=1,
        arrowcolor=TH["muted"])
    style.map("TCombobox",
        fieldbackground=[("readonly", TH["bg3"])],
        foreground=[("readonly", TH["text"])])
    style.configure("TProgressbar", thickness=8, troughcolor=TH["bg3"], background=TH["accent"])


# ── Frame helpers ─────────────────────────────────────────
def Frame(parent, bg=None, **kw):
    return tk.Frame(parent, bg=bg or TH["bg2"], **kw)

def Card(parent, **kw):
    f = tk.Frame(parent, bg=TH["card"],
                 highlightbackground=TH["border"],
                 highlightthickness=1, **kw)
    return f

def Label(parent, text="", font=None, color=None, bg=None, **kw):
    return tk.Label(parent, text=text, font=font or (FONT, 10),
                    fg=color or TH["text"], bg=bg or TH["bg2"], **kw)

def Entry(parent, show=None, **kw):
    e = tk.Entry(parent, bg=TH["bg3"], fg=TH["text"],
                 insertbackground=TH["text"],
                 relief="flat", font=(FONT, 11),
                 highlightbackground=TH["border"],
                 highlightthickness=1,
                 highlightcolor=TH["accent"],
                 show=show or "", **kw)
    # Focus effects
    e.bind("<FocusIn>", lambda e_in: e.config(highlightbackground=TH["accent"]))
    e.bind("<FocusOut>", lambda e_out: e.config(highlightbackground=TH["border"]))
    return e

def Button(parent, text, command=None, color=None, fg=None,
           width=None, height=None, font=None, **kw):
    bg_color = color or TH["accent"]
    hover_color = TH["accent2"] if color is None else bg_color # Default hover
    
    # Calculate a slightly lighter color for hover if it's a custom color
    if color and color != TH["accent"]:
        # Simple brighten logic could be added, but for now just use the same or a predefined hover
        if color == TH["green"]: hover_color = "#34d399"
        elif color == TH["red"]: hover_color = "#fb7185"
        elif color == TH["yellow"]: hover_color = "#fbbf24"

    b = tk.Button(parent, text=text, command=command,
                  bg=bg_color,
                  fg=fg or TH["white"],
                  activebackground=hover_color,
                  activeforeground=TH["white"],
                  relief="flat", cursor="hand2",
                  font=font or (FONT, 11, "bold"),
                  padx=20, pady=8, **kw)
    if width:  b.config(width=width)
    if height: b.config(height=height)
    
    # Hover effects
    b.bind("<Enter>", lambda e: b.config(bg=hover_color))
    b.bind("<Leave>", lambda e: b.config(bg=bg_color))
    return b

def DangerButton(parent, text, command=None, **kw):
    return Button(parent, text, command, color=TH["red"],
                  **kw)

def GreenButton(parent, text, command=None, **kw):
    return Button(parent, text, command, color=TH["green"],
                  **kw)

def Separator(parent, orient="h", **kw):
    if orient == "h":
        return tk.Frame(parent, bg=TH["border"], height=1, **kw)
    return tk.Frame(parent, bg=TH["border"], width=1, **kw)

def ScrollableTree(parent, columns, headings, height=12):
    frame = tk.Frame(parent, bg=TH["bg2"])
    tree  = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    vsb   = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    hsb   = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    for col, heading in zip(columns, headings):
        tree.heading(col, text=heading)
        tree.column(col, width=120, anchor="w")

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)

    # Alternating row colors
    tree.tag_configure("odd",  background=TH["card"])
    tree.tag_configure("even", background=TH["bg3"])
    tree.tag_configure("low",  background="#2d1b1b", foreground=TH["red"])
    tree.tag_configure("good", foreground=TH["green"])

    return frame, tree


# ── CAPTCHA ───────────────────────────────────────────────
class Captcha:
    def __init__(self):
        self.code = ""
        self.refresh()

    def refresh(self):
        chars = string.ascii_uppercase + string.digits
        self.code = "".join(random.choices(chars, k=6))
        return self.code

    def verify(self, user_input):
        return user_input.upper() == self.code.upper()


# ── Stat Card ─────────────────────────────────────────────
class StatCard(tk.Frame):
    def __init__(self, parent, title, value, icon="", color=None, **kw):
        super().__init__(parent, bg=TH["card"],
                         highlightbackground=TH["border"],
                         highlightthickness=1, **kw)
        color = color or TH["accent"]
        
        inner = tk.Frame(self, bg=TH["card"])
        inner.pack(fill="both", expand=True, padx=20, pady=18)
        
        # Header: Icon + Title
        header = tk.Frame(inner, bg=TH["card"])
        header.pack(fill="x", anchor="w")
        
        tk.Label(header, text=icon, bg=TH["card"],
                 fg=color, font=(FONT, 14)).pack(side="left", padx=(0, 8))
        tk.Label(header, text=title.upper(), bg=TH["card"],
                 fg=TH["muted"], font=(FONT, 9, "bold")).pack(side="left")
        
        # Value
        tk.Label(inner, text=str(value), bg=TH["card"],
                 fg=TH["text"], font=(FONT, 28, "bold")).pack(anchor="w", pady=(10, 0))
        
        # Bottom indicator line
        tk.Frame(self, bg=color, height=3).pack(side="bottom", fill="x")

    def update_value(self, value):
        for w in self.winfo_children():
            if isinstance(w, tk.Frame): # inner
                for ww in w.winfo_children():
                    if isinstance(ww, tk.Label) and ww.cget("font") == f"{FONT} 28 bold":
                        ww.config(text=str(value))


# ── Toast notification ────────────────────────────────────
def toast(root, message, color=None, duration=2500):
    color = color or TH["green"]
    t = tk.Toplevel(root)
    t.overrideredirect(True)
    t.attributes("-topmost", True)
    t.configure(bg=TH["bg3"], highlightbackground=color, highlightthickness=1)
    
    inner = tk.Frame(t, bg=TH["bg3"])
    inner.pack(padx=2, pady=2)
    
    tk.Label(inner, text="✓" if color == TH["green"] else "!", bg=TH["bg3"], fg=color,
             font=(FONT, 12, "bold")).pack(side="left", padx=(12, 8), pady=12)
    tk.Label(inner, text=message, bg=TH["bg3"], fg=TH["text"],
             font=(FONT, 10, "bold")).pack(side="left", padx=(0, 16))
    
    # Position bottom-right
    root.update_idletasks()
    x = root.winfo_x() + root.winfo_width() - 360
    y = root.winfo_y() + root.winfo_height() - 80
    t.geometry(f"+{x}+{y}")
    root.after(duration, t.destroy)


# ── Section Header ────────────────────────────────────────
def SectionHeader(parent, title, subtitle="", bg=None):
    bg = bg or TH["bg2"]
    f  = tk.Frame(parent, bg=bg)
    tk.Label(f, text=title, bg=bg, fg=TH["text"],
             font=(FONT, 20, "bold")).pack(anchor="w")
    if subtitle:
        tk.Label(f, text=subtitle, bg=bg, fg=TH["muted"],
                 font=(FONT, 10)).pack(anchor="w", pady=(2, 0))
    tk.Frame(f, bg=TH["border"], height=1).pack(fill="x", pady=(16, 0))
    return f


# ── Dialog Form ───────────────────────────────────────────
class FormDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, on_save, initial=None):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=TH["bg2"])
        self.resizable(False, False)
        self.grab_set()
        self.on_save = on_save
        self.entries = {}

        tk.Label(self, text=title, bg=TH["bg2"], fg=TH["text"],
                 font=(FONT, 14, "bold")).pack(padx=24, pady=(20, 4), anchor="w")
        Separator(self).pack(fill="x", padx=24, pady=(0, 16))

        form = tk.Frame(self, bg=TH["bg2"])
        form.pack(padx=24, fill="x")

        for label, key, ftype, opts in fields:
            tk.Label(form, text=label, bg=TH["bg2"], fg=TH["muted"],
                     font=(FONT, 10)).pack(anchor="w", pady=(8, 2))
            if ftype == "entry":
                e = Entry(form)
                e.pack(fill="x", ipady=6)
                if initial and key in initial:
                    e.insert(0, str(initial[key]))
                self.entries[key] = e
            elif ftype == "combo":
                var = tk.StringVar()
                cb = ttk.Combobox(form, textvariable=var, values=opts,
                                  state="readonly", font=(FONT, 10))
                cb.pack(fill="x", ipady=4)
                if initial and key in initial:
                    cb.set(str(initial[key]))
                elif opts:
                    cb.set(opts[0])
                self.entries[key] = cb
            elif ftype == "password":
                e = Entry(form, show="•")
                e.pack(fill="x", ipady=6)
                if initial and key in initial:
                    e.insert(0, str(initial[key]))
                self.entries[key] = e

        Separator(self).pack(fill="x", padx=24, pady=16)
        btn_row = tk.Frame(self, bg=TH["bg2"])
        btn_row.pack(padx=24, pady=(0, 20), fill="x")
        Button(btn_row, "Save", command=self._save,
               color=TH["green"]).pack(side="right", padx=(8, 0))
        Button(btn_row, "Cancel", command=self.destroy,
               color=TH["muted2"]).pack(side="right")

    def _save(self):
        data = {}
        for k, w in self.entries.items():
            data[k] = w.get().strip()
        self.on_save(data)
        self.destroy()
