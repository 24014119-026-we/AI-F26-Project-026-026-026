"""Generate clean high-resolution Architecture and Workflow diagrams for documentation and slides."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt


def draw_rounded_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str = "",
    facecolor: str = "#EFF6FF",
    edgecolor: str = "#1D4ED8",
    title_color: str = "#0F172A",
    body_color: str = "#334155",
    fontsize_title: int = 11,
    fontsize_body: int = 9,
) -> None:
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.004,rounding_size=0.02",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=2.0,
    )
    ax.add_patch(box)
    if body:
        ax.text(
            x + w / 2,
            y + h * 0.68,
            title,
            ha="center",
            va="center",
            fontsize=fontsize_title,
            fontweight="bold",
            color=title_color,
        )
        ax.text(
            x + w / 2,
            y + h * 0.30,
            body,
            ha="center",
            va="center",
            fontsize=fontsize_body,
            color=body_color,
            linespacing=1.3,
        )
    else:
        ax.text(
            x + w / 2,
            y + h / 2,
            title,
            ha="center",
            va="center",
            fontsize=fontsize_title,
            fontweight="bold",
            color=title_color,
        )


def draw_arrow(ax, x1: float, y1: float, x2: float, y2: float, label: str = "", color: str = "#1E293B") -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", lw=1.9, color=color),
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my + 0.02,
            label,
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=color,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.9),
        )


def build_architecture_diagram(out_path: Path) -> None:
    """Create the 3-stage Intelligent Agent Architecture Diagram (Perception, Decision, Action)."""
    fig, ax = plt.subplots(figsize=(12, 6.8), dpi=220)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(
        0.5,
        0.95,
        "Smart Study Planner Agent — System & Agent Architecture",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        0.5,
        0.905,
        "Three-Stage Local Intelligent Agent (Perception -> Decision -> Action) with CSV Persistence",
        ha="center",
        va="center",
        fontsize=10,
        color="#475569",
    )

    # Top User Interface Layer
    draw_rounded_box(
        ax,
        0.06,
        0.74,
        0.88,
        0.12,
        "Presentation & Interaction Layer (Streamlit Dashboard + Python CLI)",
        "app.py (6-Page Web Dashboard, Plotly Visuals)   |   main.py (Interactive & Demo CLI)   |   Student Input & Task Management",
        facecolor="#F1F5F9",
        edgecolor="#0F172A",
    )

    # Stage 1: Perception
    draw_rounded_box(
        ax,
        0.05,
        0.38,
        0.26,
        0.27,
        "1. PERCEPTION",
        "TaskManager & DataManager\n• Student Profile & Roll No.\n• Assignments, Quizzes, Exams\n• Deadlines & Difficulty\n• Estimated Hours\n• Available Daily Hours",
        facecolor="#EFF6FF",
        edgecolor="#2563EB",
        title_color="#1E3A8A",
    )

    # Stage 2: Decision
    draw_rounded_box(
        ax,
        0.37,
        0.38,
        0.26,
        0.27,
        "2. DECISION",
        "PriorityEngine & StudyScheduler\n• Deadline Urgency (0–50 pts)\n• Difficulty & Type Weights\n• Capacity Pressure Scoring\n• Critical/High/Med/Low Tiers\n• Fit Tasks + Breaks / Defer Overflow",
        facecolor="#FEF3C7",
        edgecolor="#D97706",
        title_color="#92400E",
    )

    # Stage 3: Action
    draw_rounded_box(
        ax,
        0.69,
        0.38,
        0.26,
        0.27,
        "3. ACTION",
        "ReportGenerator & Output\n• Prioritized Task List\n• Daily Study Timetable\n• Urgent Deadline Alerts\n• Completed vs Pending Report\n• Analytics & CSV Exports",
        facecolor="#ECFDF5",
        edgecolor="#059669",
        title_color="#065F46",
    )

    # Bottom Data Storage Layer
    draw_rounded_box(
        ax,
        0.06,
        0.08,
        0.88,
        0.18,
        "Local CSV Data Persistence Layer (Pandas + Python Datetime)",
        "data/tasks.csv  |  data/sample_tasks.csv  |  data/student_profile.csv\n"
        "reports/latest_daily_schedule.csv  |  reports/prioritized_tasks_report.csv  |  reports/study_summary_report.csv",
        facecolor="#F8FAFC",
        edgecolor="#475569",
    )

    # Arrows
    draw_arrow(ax, 0.31, 0.515, 0.37, 0.515, "Tasks & Hours", "#1D4ED8")
    draw_arrow(ax, 0.63, 0.515, 0.69, 0.515, "Plan & Scores", "#B45309")
    draw_arrow(ax, 0.18, 0.74, 0.18, 0.65, "Input", "#0F172A")
    draw_arrow(ax, 0.82, 0.65, 0.82, 0.74, "Visuals", "#059669")
    draw_arrow(ax, 0.18, 0.38, 0.18, 0.26, "Read/Write", "#475569")
    draw_arrow(ax, 0.82, 0.38, 0.82, 0.26, "Save CSV", "#059669")

    plt.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def build_workflow_diagram(out_path: Path) -> None:
    """Create the step-by-step System Workflow Diagram matching Section 4 & Proposal."""
    fig, ax = plt.subplots(figsize=(11.5, 7.6), dpi=220)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(
        0.5,
        0.96,
        "Smart Study Planner Agent — Operational Workflow",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
    )

    # Left column flow (Start -> Collect -> Read -> Analyze -> Calculate -> Sort)
    steps_left = [
        ("1. Start Study Planner Agent", "#0F172A", "#FFFFFF", "#0F172A"),
        ("2. Collect Student Information", "#EFF6FF", "#0F172A", "#2563EB"),
        ("3. Read Tasks, Deadlines & Difficulty", "#EFF6FF", "#0F172A", "#2563EB"),
        ("4. Analyze Available Study Hours", "#EFF6FF", "#0F172A", "#2563EB"),
        ("5. Calculate Task Priorities (0–100)", "#FEF3C7", "#0F172A", "#D97706"),
        ("6. Sort Tasks by Priority & Deadline", "#FEF3C7", "#0F172A", "#D97706"),
    ]

    y_positions = [0.78, 0.65, 0.52, 0.39, 0.26, 0.13]
    for idx, (label, fc, tc, ec) in enumerate(steps_left):
        y = y_positions[idx]
        draw_rounded_box(
            ax, 0.05, y, 0.37, 0.082, label, facecolor=fc, edgecolor=ec, title_color=tc, fontsize_title=10
        )
        if idx < len(steps_left) - 1:
            draw_arrow(ax, 0.235, y, 0.235, y_positions[idx + 1] + 0.082, color="#334155")

    # Right column flow (Generate Schedule -> Check Time -> Schedule / Defer -> Report -> Save -> Display)
    draw_rounded_box(
        ax,
        0.54,
        0.78,
        0.41,
        0.082,
        "7. Generate Daily Study Schedule",
        facecolor="#FEF3C7",
        edgecolor="#D97706",
        fontsize_title=10,
    )

    draw_rounded_box(
        ax,
        0.54,
        0.63,
        0.41,
        0.092,
        "8. Check Available Study Time",
        "Does task duration fit remaining daily hours?",
        facecolor="#FFF7ED",
        edgecolor="#EA580C",
        fontsize_title=10,
        fontsize_body=8.5,
    )

    draw_rounded_box(
        ax,
        0.52,
        0.46,
        0.20,
        0.10,
        "9a. Schedule Task",
        "Add study slot + break",
        facecolor="#ECFDF5",
        edgecolor="#059669",
        fontsize_title=9.5,
        fontsize_body=8.2,
    )
    draw_rounded_box(
        ax,
        0.76,
        0.46,
        0.20,
        0.10,
        "9b. Keep Pending",
        "Defer overflow task",
        facecolor="#FEF2F2",
        edgecolor="#DC2626",
        fontsize_title=9.5,
        fontsize_body=8.2,
    )

    draw_rounded_box(
        ax,
        0.54,
        0.32,
        0.41,
        0.082,
        "10. Generate Analytics & Study Report",
        facecolor="#ECFDF5",
        edgecolor="#059669",
        fontsize_title=10,
    )
    draw_rounded_box(
        ax,
        0.54,
        0.19,
        0.41,
        0.082,
        "11. Save CSV Files (data/ & reports/)",
        facecolor="#EFF6FF",
        edgecolor="#2563EB",
        fontsize_title=10,
    )
    draw_rounded_box(
        ax,
        0.54,
        0.06,
        0.41,
        0.082,
        "12. Display Final Study Plan & Charts",
        facecolor="#0F172A",
        edgecolor="#0F172A",
        title_color="#FFFFFF",
        fontsize_title=10,
    )

    # Connector from step 6 to step 7
    ax.plot([0.42, 0.48, 0.48, 0.54], [0.171, 0.171, 0.821, 0.821], color="#334155", lw=1.9)
    draw_arrow(ax, 0.51, 0.821, 0.54, 0.821, color="#334155")

    draw_arrow(ax, 0.745, 0.78, 0.745, 0.722, color="#334155")
    draw_arrow(ax, 0.67, 0.63, 0.62, 0.56, "Yes", "#059669")
    draw_arrow(ax, 0.82, 0.63, 0.86, 0.56, "No", "#DC2626")
    draw_arrow(ax, 0.62, 0.46, 0.68, 0.402, color="#059669")
    draw_arrow(ax, 0.86, 0.46, 0.81, 0.402, color="#DC2626")
    draw_arrow(ax, 0.745, 0.32, 0.745, 0.272, color="#334155")
    draw_arrow(ax, 0.745, 0.19, 0.745, 0.142, color="#334155")

    plt.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "diagrams"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_architecture_diagram(out_dir / "architecture_diagram.png")
    build_workflow_diagram(out_dir / "workflow_diagram.png")
    print(f"Diagrams saved to {out_dir}")
