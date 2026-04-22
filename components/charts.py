"""
components/charts.py  —  All matplotlib charts
"""
import tkinter as tk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
import numpy as np

# Dark theme for matplotlib
DARK = {
    "bg":      "#1e222d", # Match TH["card"]
    "fg":      "#f1f5f9", # Match TH["text"]
    "grid":    "#2d3341", # Match TH["border"]
    "accent":  "#4f46e5", # Match TH["accent"]
    "green":   "#10b981", # Match TH["green"]
    "red":     "#ef4444", # Match TH["red"]
    "yellow":  "#f59e0b", # Match TH["yellow"]
    "purple":  "#8b5cf6", # Match TH["purple"]
    "orange":  "#f97316", # Orange
    "white":   "#ffffff", # Standard white
}
plt.rcParams.update({
    "figure.facecolor":   DARK["bg"],
    "axes.facecolor":     DARK["bg"],
    "axes.edgecolor":     DARK["grid"],
    "axes.labelcolor":    DARK["fg"],
    "xtick.color":        DARK["fg"],
    "ytick.color":        DARK["fg"],
    "text.color":         DARK["fg"],
    "grid.color":         DARK["grid"],
    "grid.linestyle":     "--",
    "grid.alpha":         0.3,
    "font.family":        "Segoe UI",
    "axes.titlesize":     12,
    "axes.titleweight":   "bold",
    "axes.titlecolor":    DARK["fg"],
    "axes.spines.top":    False,
    "axes.spines.right":  False,
})


def embed_figure(fig, parent):
    """Embed a matplotlib figure into a tkinter frame."""
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    return canvas.get_tk_widget()


def attendance_bar_chart(parent, data, title="Student Attendance %"):
    """
    Bar chart of student attendance percentages.
    data = [{"name": str, "percentage": float}, ...]
    """
    fig, ax = plt.subplots(figsize=(7, 3.5))
    if not data:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center",
                fontsize=12, color=DARK["fg"], transform=ax.transAxes)
    else:
        names = [(d.get("name") or "Unknown").split()[0] for d in data]
        pcts  = [float(d.get("percentage") or 0) for d in data]
        colors = [DARK["red"] if p < 75 else DARK["green"] for p in pcts]

        bars = ax.bar(range(len(names)), pcts, color=colors, width=0.5, zorder=2)
        ax.axhline(75, color=DARK["yellow"], linestyle="--", linewidth=1.5,
                alpha=0.6, label="75% threshold", zorder=3)
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=30, ha="right", fontsize=9)
        ax.set_ylim(0, 115)
        ax.set_ylabel("Attendance %", fontsize=9)
        ax.grid(axis="y", zorder=0)
        ax.legend(fontsize=8, frameon=False)
        # Value labels
        for bar, pct in zip(bars, pcts):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    f"{int(pct)}%", ha="center", va="bottom", fontsize=8,
                    color=DARK["fg"], fontweight="bold")
    fig.tight_layout()
    widget = embed_figure(fig, parent)
    plt.close(fig)
    return widget


def pie_chart(parent, present, absent, late, title=""):
    """Pie chart — Present / Absent / Late."""
    fig, ax = plt.subplots(figsize=(4, 3.5))
    total = present + absent + late
    if total == 0:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center",
                fontsize=12, color=DARK["fg"], transform=ax.transAxes)
        widget = embed_figure(fig, parent)
        plt.close(fig)
        return widget

    sizes  = [present, absent, late]
    labels = ["Present", "Absent", "Late"]
    colors = [DARK["green"], DARK["red"], DARK["yellow"]]
    
    # Donut chart
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, colors=colors,
        autopct="%1.0f%%", startangle=140, pctdistance=0.8,
        textprops={"color": DARK["fg"], "fontsize": 9, "fontweight": "bold"},
        wedgeprops={"linewidth": 3, "edgecolor": DARK["bg"], "width": 0.4})
    
    ax.text(0, 0, f"Total\n{total}", ha="center", va="center", 
            fontsize=12, color=DARK["fg"], fontweight="bold")
    
    fig.tight_layout()
    widget = embed_figure(fig, parent)
    plt.close(fig)
    return widget


def line_chart(parent, data, title="Attendance Trend"):
    """
    Line chart — monthly trend.
    data = [{"date": str, "present": int, "total": int}, ...]
    """
    fig, ax = plt.subplots(figsize=(7, 3.5))
    if not data:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center",
                fontsize=12, color=DARK["fg"], transform=ax.transAxes)
    else:
        dates = [str(d["date"])[-5:] for d in data]
        pcts  = [round(((d.get("present") or 0) + (d.get("late") or 0)) / d["total"] * 100, 1)
                 if d.get("total", 0) > 0 else 0 for d in data]
        ax.plot(dates, pcts, color=DARK["accent"], linewidth=3, marker="o",
                markersize=6, markerfacecolor=DARK["white"], zorder=3)
        ax.fill_between(dates, pcts, alpha=0.1, color=DARK["accent"])
        ax.axhline(75, color=DARK["yellow"], linestyle="--",
                   linewidth=1.5, alpha=0.6, label="75% threshold")
        ax.set_ylim(0, 115)
        ax.set_ylabel("Attendance %", fontsize=9)
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(dates, rotation=30, ha="right", fontsize=9)
        ax.grid(axis="y")
        ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    widget = embed_figure(fig, parent)
    plt.close(fig)
    return widget


def class_comparison_bar(parent, data, title=""):
    """
    Horizontal bar chart — class comparison.
    data = [{"class_name": str, "percentage": float}, ...]
    """
    fig, ax = plt.subplots(figsize=(6, 3.5))
    if not data:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center",
                fontsize=12, color=DARK["fg"], transform=ax.transAxes)
    else:
        classes = [d["class_name"] for d in data]
        pcts    = [float(d.get("percentage") or 0) for d in data]
        colors  = [DARK["red"] if p < 75 else DARK["accent"] for p in pcts]
        bars = ax.barh(classes, pcts, color=colors, height=0.4, zorder=2)
        ax.axvline(75, color=DARK["yellow"], linestyle="--",
                   linewidth=1.5, alpha=0.6, label="75% min", zorder=3)
        ax.set_xlim(0, 115)
        ax.set_xlabel("Attendance %", fontsize=9)
        ax.set_yticks(range(len(classes)))
        ax.set_yticklabels(classes, fontsize=9)
        ax.grid(axis="x", zorder=0)
        ax.legend(fontsize=8, frameon=False)
        for bar, pct in zip(bars, pcts):
            ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
                    f"{int(pct)}%", va="center", fontsize=9, color=DARK["fg"], fontweight="bold")
    fig.tight_layout()
    widget = embed_figure(fig, parent)
    plt.close(fig)
    return widget


def _empty_chart(parent, title):
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.text(0.5, 0.5, "No Data Available", ha="center", va="center",
            fontsize=12, color=DARK["fg"], transform=ax.transAxes)
    ax.set_title(title)
    fig.tight_layout()
    widget = embed_figure(fig, parent)
    plt.close(fig)
    return widget
