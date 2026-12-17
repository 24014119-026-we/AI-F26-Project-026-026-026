"""Build a professional 12-slide PowerPoint presentation (PPTX) with genuine screenshots."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = ROOT / "screenshots"
DIAGRAMS_DIR = ROOT / "documentation" / "diagrams"
DOC_DIR = ROOT / "documentation"
PRES_DIR = ROOT / "presentation"

# Modern University Navy / Slate / Blue Palette
NAVY = RGBColor(15, 23, 42)
BLUE = RGBColor(30, 58, 138)
ACCENT = RGBColor(37, 99, 235)
TEAL = RGBColor(5, 150, 105)
AMBER = RGBColor(217, 119, 6)
SLATE = RGBColor(71, 85, 105)
LIGHT_BG = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", slide_num: int = 1) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(11.5), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Calibri"
    r.font.size = Pt(26)
    r.font.bold = True
    r.font.color.rgb = NAVY

    if subtitle:
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = SLATE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.32))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.RIGHT
    fr = fp.add_run()
    fr.text = f"Smart Study Planner Agent  |  Slide {slide_num} of 12"
    fr.font.name = "Calibri"
    fr.font.size = Pt(10)
    fr.font.color.rgb = SLATE


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: List[str],
    accent_color: RGBColor = ACCENT,
    fill_color: RGBColor = WHITE,
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.44), Inches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(16)
    r0.font.bold = True
    r0.font.color.rgb = accent_color

    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = f"•  {b}"
        r.font.name = "Calibri"
        r.font.size = Pt(13)
        r.font.color.rgb = NAVY


def add_screenshot_box(slide, img_path: Path, left: float, top: float, width: float, caption: str) -> None:
    if img_path.exists():
        slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(width))
    tb = slide.shapes.add_textbox(Inches(left), Inches(top + width * 0.625 + 0.04), Inches(width), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = caption
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = SLATE


def build_presentation(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Title & Team Members
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)
    accent_band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.35), Inches(7.5))
    accent_band.fill.solid()
    accent_band.fill.fore_color.rgb = ACCENT
    accent_band.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.4), Inches(2.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    r = p.add_run()
    r.text = "SMART STUDY PLANNER AGENT"
    r.font.name = "Calibri"
    r.font.size = Pt(42)
    r.font.bold = True
    r.font.color.rgb = WHITE

    p2 = tf1.add_paragraph()
    p2.space_before = Pt(12)
    r2 = p2.add_run()
    r2.text = "Intelligent Task Prioritization, Deadline Analysis & Daily Study Timetable Generation"
    r2.font.name = "Calibri"
    r2.font.size = Pt(19)
    r2.font.color.rgb = RGBColor(191, 219, 254)

    team_rows = [
        ("Tayyab Ali", "24014119-026", "Student info & academic task collection"),
        ("Hussnain", "24014119-028", "Priority calculation & deadline analysis"),
        ("Hassan Jamil", "24014119-039 | GitHub: 24014119-026-we", "Daily schedule generation & reporting"),
    ]
    for idx, (name, roll, role) in enumerate(team_rows):
        add_card(
            s1,
            left=1.0 + idx * 3.9,
            top=4.15,
            width=3.6,
            height=2.1,
            title=name,
            bullets=[roll, role],
            accent_color=ACCENT,
            fill_color=RGBColor(30, 41, 59),
        )
        # Re-color text inside dark cards to white
        shape_tb = s1.shapes[-1]
        for pi, para in enumerate(shape_tb.text_frame.paragraphs):
            for run in para.runs:
                run.font.color.rgb = RGBColor(147, 197, 253) if pi == 0 else WHITE

    # SLIDE 2: Introduction & Project Overview
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, LIGHT_BG)
    add_header(s2, "Introduction & Project Overview", "Helping university students turn academic overload into a structured daily plan", 2)
    add_card(
        s2, 0.7, 1.45, 5.8, 2.5, "What It Is",
        [
            "An intelligent local Python agent built for university students.",
            "Analyzes assignments, quizzes, exams, and semester projects.",
            "Generates realistic daily study timetables with zero cloud/API dependency.",
        ],
        BLUE,
    )
    add_card(
        s2, 6.8, 1.45, 5.8, 2.5, "Target Users & Need",
        [
            "University students juggling multiple courses and tight deadlines.",
            "Eliminates guesswork about what to study first each day.",
            "Persists tasks, profiles, and schedules locally in CSV format.",
        ],
        TEAL,
    )
    add_card(
        s2, 0.7, 4.25, 11.9, 2.45, "Core Capabilities at a Glance",
        [
            "Interactive 6-page Streamlit Web Dashboard + Python CLI (main.py).",
            "Transparent 0–100 priority scoring (Critical, High, Medium, Low tiers).",
            "Smart daily scheduling with recovery breaks and automatic pending overflow handling.",
            "Visual progress analytics and one-click CSV report exports.",
        ],
        ACCENT,
    )

    # SLIDE 3: Problem Statement
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, LIGHT_BG)
    add_header(s3, "Problem Statement", "Why standard to-do lists fail university students during peak semester weeks", 3)
    add_card(
        s3, 0.7, 1.5, 3.8, 4.9, "Competing Deadlines",
        [
            "Assignments, quizzes, and exams often cluster in the same week.",
            "Flat lists do not highlight urgent or overdue deliverables.",
            "Students react to the loudest task instead of the highest-impact one.",
        ],
        RGBColor(220, 38, 38),
    )
    add_card(
        s3, 4.75, 1.5, 3.8, 4.9, "Unrealistic Time Plans",
        [
            "Students overestimate how many tasks fit into daily study hours.",
            "Ignoring task difficulty and estimated duration causes burnout.",
            "No automatic distinction between today's focus and deferred tasks.",
        ],
        AMBER,
    )
    add_card(
        s3, 8.8, 1.5, 3.8, 4.9, "Tool & Cost Barriers",
        [
            "Many AI planners require paid subscriptions or cloud API keys.",
            "Manual spreadsheets lack interactive priority & timetable charts.",
            "Students need an offline-ready, transparent local solution.",
        ],
        BLUE,
    )

    # SLIDE 4: Objectives & Proposed Solution
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, LIGHT_BG)
    add_header(s4, "Project Objectives & Proposed Solution", "From raw task entry to an automated, realistic study schedule", 4)
    add_card(
        s4, 0.7, 1.5, 5.8, 5.1, "Key Project Objectives",
        [
            "Organize academic tasks across subjects and assessment types.",
            "Identify urgent and critical deadlines automatically.",
            "Compute objective priority scores from deadline, difficulty, and duration.",
            "Generate conflict-free daily schedules respecting available hours.",
            "Keep overflow tasks pending and export progress reports to CSV.",
        ],
        BLUE,
    )
    add_card(
        s4, 6.8, 1.5, 5.8, 5.1, "Proposed Local Agent Solution",
        [
            "Modular 3-stage agent: Perception -> Decision -> Action.",
            "Streamlit dashboard for visual task management & Plotly analytics.",
            "Interactive & demo CLI (python main.py) matching proposal specs.",
            "Built-in 10-task university sample dataset for 5-minute demos.",
            "Verified with automated pytest unit & persistence tests.",
        ],
        TEAL,
    )

    # SLIDE 5: Technologies & Tools Used
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, LIGHT_BG)
    add_header(s5, "Technologies & Tools Used", "100% open-source local Python stack — no paid APIs or cloud dependencies", 5)
    tech_cards = [
        ("Python 3.14 & Datetime", ["Core agent logic & validation", "Exact deadline countdown math", "Chronological time-slot calculation"], BLUE),
        ("Pandas & CSV Storage", ["Task & schedule DataFrames", "Zero-setup local CSV persistence", "Subject workload aggregations"], TEAL),
        ("Streamlit & Plotly", ["6-page interactive GUI dashboard", "Interactive charts & timelines", "Direct CSV download buttons"], ACCENT),
        ("pytest, DOCX, PDF, PPTX", ["Automated unit & restart tests", "Matplotlib architecture diagrams", "Professional report & slide exports"], AMBER),
    ]
    for i, (t_title, t_bullets, t_col) in enumerate(tech_cards):
        col = i % 2
        row = i // 2
        add_card(s5, 0.7 + col * 6.1, 1.5 + row * 2.75, 5.8, 2.45, t_title, t_bullets, t_col)

    # SLIDE 6: Intelligent Agent Architecture
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, LIGHT_BG)
    add_header(s6, "Intelligent Agent Architecture", "Three-stage Perception -> Decision -> Action architecture", 6)
    arch_img = DIAGRAMS_DIR / "architecture_diagram.png"
    if arch_img.exists():
        s6.shapes.add_picture(str(arch_img), Inches(1.76), Inches(1.28), width=Inches(9.8))

    # SLIDE 7: System Workflow Diagram
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, LIGHT_BG)
    add_header(s7, "System Operational Workflow", "12-step execution pipeline from student input to CSV-persisted study plan", 7)
    wf_img = DIAGRAMS_DIR / "workflow_diagram.png"
    if wf_img.exists():
        s7.shapes.add_picture(str(wf_img), Inches(2.42), Inches(1.25), width=Inches(8.5))

    # SLIDE 8: Priority Calculation & Smart Scheduling
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, LIGHT_BG)
    add_header(s8, "Priority Calculation & Smart Scheduling", "Deterministic scoring formula paired with capacity-aware timetabling", 8)
    add_card(
        s8, 0.7, 1.5, 5.8, 5.1, "Priority Score (0 – 100 Points)",
        [
            "Deadline Urgency (0–50 pts): Overdue=50, Today=48, 1d=46, 2d=39.",
            "Difficulty Level (8–25 pts): Hard=25, Medium=16, Easy=8.",
            "Effort & Capacity Pressure (0–15 pts): Balances hours vs. daily cap.",
            "Task Type Impact (5–10 pts): Exam=10, Project=8, Assignment=6, Quiz=5.",
            "Tiers: Critical (>=75) | High (55–74.9) | Medium (35–54.9) | Low (<35).",
        ],
        AMBER,
    )
    add_card(
        s8, 6.8, 1.5, 5.8, 5.1, "Smart Daily Scheduler",
        [
            "Sorts pending tasks by Priority Score, then closest deadline.",
            "Selects tasks that fit strictly within daily available hours.",
            "Inserts 15-minute restorative breaks between consecutive tasks.",
            "Warns student & keeps overflow tasks in Pending list if hours are tight.",
            "Saves daily timetable to reports/latest_daily_schedule.csv.",
        ],
        TEAL,
    )

    # SLIDE 9: Actual Application Dashboard Screenshot
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, LIGHT_BG)
    add_header(s9, "Actual Application — Main Dashboard", "Live Streamlit interface showing KPIs, agent stage pills, charts, and deadlines", 9)
    add_screenshot_box(
        s9,
        SCREENSHOTS_DIR / "01_main_dashboard.png",
        left=2.36,
        top=1.28,
        width=8.6,
        caption="Live Main Dashboard captured from running Streamlit application (http://localhost:8501).",
    )

    # SLIDE 10: Actual Application Features & Screenshots
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, LIGHT_BG)
    add_header(s10, "Actual Application — Core Features in Action", "Real screenshots of Task Entry, Priority Analysis, Daily Timetable & Analytics", 10)
    add_screenshot_box(
        s10, SCREENSHOTS_DIR / "02_add_task_interface.png",
        left=0.65, top=1.35, width=3.9,
        caption="Add Academic Task Form",
    )
    add_screenshot_box(
        s10, SCREENSHOTS_DIR / "04_priority_analysis.png",
        left=4.72, top=1.35, width=3.9,
        caption="Intelligent Priority Ranking",
    )
    add_screenshot_box(
        s10, SCREENSHOTS_DIR / "05_daily_study_timetable.png",
        left=8.78, top=1.35, width=3.9,
        caption="Generated Daily Study Timetable",
    )
    add_screenshot_box(
        s10, SCREENSHOTS_DIR / "07_analytics_dashboard.png",
        left=2.55, top=4.22, width=3.9,
        caption="Reports & Subject Workload Analytics",
    )
    add_screenshot_box(
        s10, SCREENSHOTS_DIR / "09_exported_reports_csv.png",
        left=6.88, top=4.22, width=3.9,
        caption="Exported CSV Study Reports Preview",
    )

    # SLIDE 11: Testing, Results & Project Outcomes
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, LIGHT_BG)
    add_header(s11, "Testing, Results & Project Outcomes", "Verified via automated pytest suite, CLI demo, and live browser execution", 11)
    test_file = DOC_DIR / "test_results.json"
    test_info = json.loads(test_file.read_text(encoding="utf-8")) if test_file.exists() else {"passed": 0, "total": 0}
    add_card(
        s11, 0.7, 1.5, 5.8, 5.1, "Verification & Test Results",
        [
            f"Automated pytest suite: {test_info.get('passed', 0)}/{test_info.get('total', 0)} test cases passed.",
            "Tested task validation, CRUD edits, completion toggling & deletion.",
            "Tested overdue scoring, zero-hour capacity, and overflow deferral.",
            "Verified CSV data persistence across application restarts.",
            "Verified live Streamlit UI across all 6 pages and CSV downloads.",
        ],
        TEAL,
    )
    add_card(
        s11, 6.8, 1.5, 5.8, 5.1, "Project Deliverables Achieved",
        [
            "Modular Python source package (src/) + CLI (main.py) + GUI (app.py).",
            "10-task realistic university demonstration dataset (sample_tasks.csv).",
            "9 genuine application screenshots captured from live localhost app.",
            "Complete university Project Report in both DOCX and PDF formats.",
            "Complete README.md and pinned requirements.txt for easy setup.",
        ],
        BLUE,
    )

    # SLIDE 12: Conclusion & Future Enhancements
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, LIGHT_BG)
    add_header(s12, "Conclusion & Future Enhancements", "Ready for local university demonstration and future academic extensions", 12)
    add_card(
        s12, 0.7, 1.5, 5.8, 5.0, "Conclusion",
        [
            "Successfully translates the proposal into a working intelligent agent.",
            "Combines Perception, Decision, and Action with zero paid APIs.",
            "Empowers students to prioritize urgent coursework and avoid overload.",
            "All outputs are reproducible, transparent, and stored in CSV files.",
        ],
        BLUE,
    )
    add_card(
        s12, 6.8, 1.5, 5.8, 5.0, "Future Enhancements",
        [
            "Multi-day / full-week automatic task splitting for large projects.",
            "Local desktop reminders for Critical 24-hour deadlines.",
            "University LMS .ics calendar feed import.",
            "Personalized study productivity feedback loop across semesters.",
        ],
        ACCENT,
    )

    PRES_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Presentation saved: {out_path}")


if __name__ == "__main__":
    build_presentation(PRES_DIR / "Smart_Study_Planner_Presentation.pptx")
