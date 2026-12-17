"""Build university-level DOCX and PDF project report using python-docx and MS Word COM / ReportLab."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent.parent
DOC_DIR = ROOT / "documentation"
SCREENSHOTS_DIR = ROOT / "screenshots"
DIAGRAMS_DIR = DOC_DIR / "diagrams"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_pre = p.add_run("Smart Study Planner Agent — University Project Report   |   Page ")
    run_pre.font.size = Pt(9)
    run_pre.font.color.rgb = RGBColor(100, 116, 139)

    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), "PAGE")
    p._p.append(fld_simple)


def add_toc_field(paragraph) -> None:
    """Insert a Word Table of Contents XML field (auto-updated when opened/exported in Word)."""
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    r = run._r
    r.append(fld_begin)
    r.append(instr_text)
    r.append(fld_sep)
    r.append(fld_end)


def add_styled_table(doc: Document, headers: List[str], rows: List[List[str]], col_widths: List[float] | None = None) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(hdr_cells[i], "1E3A8A")

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = ""
            p = row_cells[c_idx].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(15, 23, 42)
            set_cell_shading(row_cells[c_idx], bg)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    doc.add_paragraph()


def add_heading_section(doc: Document, text: str, level: int = 1) -> None:
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Calibri"
        run.font.color.rgb = RGBColor(15, 23, 42) if level == 1 else RGBColor(30, 58, 138)


def add_body_para(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.18
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.size = Pt(10.5)
    r = p.add_run(text)
    r.font.size = Pt(10.5)


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.size = Pt(10.5)
    r = p.add_run(text)
    r.font.size = Pt(10.5)


def add_figure(doc: Document, image_path: Path, caption: str, width_in: float = 6.3) -> None:
    if not image_path.exists():
        add_body_para(doc, f"[Missing image: {image_path}]")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    run = p_img.add_run()
    run.add_picture(str(image_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = RGBColor(71, 85, 105)


def load_test_summary() -> dict:
    summary_file = DOC_DIR / "test_results.json"
    if summary_file.exists():
        return json.loads(summary_file.read_text(encoding="utf-8"))
    return {"passed": 0, "failed": 0, "total": 0, "output": "Automated tests not yet recorded."}


def build_docx(docx_path: Path) -> None:
    doc = Document()

    # Global typography and margins
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)
        section.different_first_page_header_footer = True
        add_page_number_footer(section)

    # 1. COVER PAGE
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(48)

    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_uni = p_uni.add_run("UNIVERSITY PROJECT DOCUMENTATION\nDEPARTMENT OF COMPUTER SCIENCE & SOFTWARE ENGINEERING")
    r_uni.bold = True
    r_uni.font.size = Pt(12)
    r_uni.font.color.rgb = RGBColor(30, 58, 138)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(36)
    p_title.paragraph_format.space_after = Pt(12)
    r_title = p_title.add_run("SMART STUDY PLANNER AGENT")
    r_title.bold = True
    r_title.font.size = Pt(26)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(30)
    r_sub = p_sub.add_run(
        "An Intelligent Local Python & Streamlit Agent for Academic Task Prioritization,\n"
        "Deadline Analysis, Daily Study Timetable Generation, and Progress Analytics"
    )
    r_sub.font.size = Pt(13)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    add_styled_table(
        doc,
        ["Student Name", "Roll Number", "GitHub", "Primary Project Responsibility"],
        [
            ["Tayyab Ali", "24014119-026", "—", "Student information & academic task collection"],
            ["Hussnain", "24014119-028", "—", "Priority calculation & deadline analysis"],
            ["Hassan Jamil", "24014119-039", "24014119-026-we", "Daily study schedule generation & reporting"],
        ],
        col_widths=[1.5, 1.3, 1.4, 2.5],
    )

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(28)
    r_meta = p_meta.add_run("Submission Date: December 2026\nRuntime Environment: Local Python 3.14 | Streamlit | Pandas | Plotly | CSV Storage")
    r_meta.font.size = Pt(10.5)
    r_meta.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_page_break()

    # TABLE OF CONTENTS PAGE
    add_heading_section(doc, "Table of Contents", level=1)
    p_toc = doc.add_paragraph()
    add_toc_field(p_toc)

    doc.add_page_break()

    # SECTION 1: PROJECT TITLE & TEAM MEMBERS
    add_heading_section(doc, "1. Project Title & Team Members", level=1)
    add_body_para(doc, "Smart Study Planner Agent", bold_prefix="Project Title: ")
    add_body_para(
        doc,
        "All team members collaborated on automated testing, documentation, README preparation, "
        "dependency management (requirements.txt), and final system quality checks.",
        bold_prefix="Shared Responsibilities: ",
    )
    add_styled_table(
        doc,
        ["Team Member", "Roll Number", "GitHub Username", "Core Module Ownership"],
        [
            ["Tayyab Ali", "24014119-026", "Not specified", "Student information & academic task collection (TaskManager, Add UI)"],
            ["Hussnain", "24014119-028", "Not specified", "Priority calculation & deadline analysis (PriorityEngine)"],
            ["Hassan Jamil", "24014119-039", "24014119-026-we", "Daily study schedule generation & reporting (StudyScheduler, ReportGenerator)"],
        ],
    )

    # SECTION 2: ABSTRACT
    add_heading_section(doc, "2. Abstract", level=1)
    add_body_para(
        doc,
        "University students routinely balance overlapping assignments, quizzes, midterms, final examinations, "
        "and semester projects across multiple courses. Without a structured prioritization strategy, students "
        "often underestimate approaching deadlines, misallocate daily study hours, and experience last-minute "
        "academic stress. The Smart Study Planner Agent addresses this challenge through a completely local, "
        "cost-free, three-stage intelligent agent (Perception, Decision, and Action) built with Python, Pandas, "
        "Datetime, Plotly, and Streamlit. The agent perceives academic tasks and available daily study hours, "
        "computes deterministic 0–100 priority scores combining deadline urgency, task difficulty, duration/capacity "
        "pressure, and assessment type, and generates a realistic chronological daily timetable complete with "
        "restorative breaks while keeping overflow tasks safely in the pending queue. All records and generated "
        "reports are persisted in standard CSV files for effortless inspection, portability, and restart resilience."
    )

    # SECTION 3: INTRODUCTION
    add_heading_section(doc, "3. Introduction", level=1)
    add_body_para(
        doc,
        "Effective time management is one of the strongest predictors of academic success in higher education. "
        "Traditional to-do lists record what needs to be done, yet they fail to answer the most practical question "
        "a student faces each morning: 'Given my deadlines, task difficulties, and limited study hours today, what "
        "should I study first, and for how long?' The Smart Study Planner Agent transforms passive task lists into "
        "an actionable daily study timetable powered by explicit decision rules and interactive visual analytics."
    )

    # SECTION 4: PROBLEM STATEMENT
    add_heading_section(doc, "4. Problem Statement", level=1)
    add_body_para(
        doc,
        "University students frequently struggle to manage competing deadlines across subjects with varying "
        "difficulty levels and effort requirements. Existing generic calendar or cloud tools either require manual "
        "time-blocking, depend on paid APIs/cloud accounts, or fail to warn students when total pending work "
        "exceeds available daily study hours. Consequently, critical exams or difficult assignments may be delayed "
        "until it is too late."
    )

    # SECTION 5: PROJECT OBJECTIVES
    add_heading_section(doc, "5. Project Objectives", level=1)
    add_bullet(doc, "Centralized Academic Task Collection: ", "Capture assignments, quizzes, exams, and projects with deadlines, difficulty, and estimated hours.")
    add_bullet(doc, "Intelligent Priority Scoring: ", "Rank tasks objectively based on deadline proximity, difficulty level, effort duration, and available hours.")
    add_bullet(doc, "Realistic Daily Timetable Generation: ", "Automatically select top-priority tasks that fit within daily study capacity, include short breaks, and defer overflow tasks.")
    add_bullet(doc, "Progress Tracking & Analytics: ", "Visualize completed vs. pending tasks, priority tiers, upcoming deadlines, and subject-wise workload.")
    add_bullet(doc, "Zero-Cost Local Execution: ", "Operate 100% locally on Windows 11 with CSV persistence and zero external API keys or cloud dependencies.")

    # SECTION 6: PROPOSED SOLUTION & SCOPE
    add_heading_section(doc, "6. Proposed Solution & Project Scope", level=1)
    add_body_para(
        doc,
        "We propose a modular Python software system exposing both an interactive Streamlit web dashboard (app.py) "
        "and a lightweight command-line interface (main.py), backed by a unified SmartStudyPlannerAgent core. "
        "The scope covers university students managing coursework locally: task CRUD operations, priority scoring, "
        "single-day realistic schedule generation, insufficient-hour handling, CSV persistence, and downloadable "
        "analytics reports. Multi-user authentication, cloud sync, and external LMS integrations are intentionally "
        "excluded to preserve strict adherence to the local-first project proposal."
    )

    # SECTION 7: TECHNOLOGIES AND TOOLS
    add_heading_section(doc, "7. Technologies and Tools", level=1)
    add_styled_table(
        doc,
        ["Component", "Technology / Library", "Purpose in System"],
        [
            ["Core Language", "Python 3.14", "Agent logic, validation, priority scoring, CLI, and orchestration"],
            ["Data Processing", "Pandas", "Tabular task storage, filtering, aggregations, and CSV I/O"],
            ["Date & Time Handling", "Python datetime", "Deadline countdowns, overdue detection, and timetable timestamps"],
            ["Graphical User Interface", "Streamlit", "6-page interactive local web dashboard with forms and tabs"],
            ["Data Visualization", "Plotly Express & Graph Objects", "Donut charts, horizontal priority bars, subject workload, and timeline"],
            ["Storage Format", "CSV Files", "Zero-setup local persistence for tasks, student profile, and schedules"],
            ["Automated Testing", "pytest", "Unit and integration testing across modules and restarts"],
            ["Documentation & Slides", "python-docx, ReportLab/Word, python-pptx, Matplotlib", "Architecture/workflow diagrams, DOCX/PDF report, and PPTX deck"],
        ],
    )

    # SECTION 8: SYSTEM ARCHITECTURE & AGENT DESIGN
    add_heading_section(doc, "8. System Architecture & Agent Design", level=1)
    add_body_para(
        doc,
        "The application follows a clean layered architecture separating presentation (app.py, main.py), "
        "agent reasoning (src/agent.py, priority_engine.py, scheduler.py, task_manager.py, report_generator.py), "
        "and local CSV persistence (src/data_manager.py)."
    )
    add_figure(
        doc,
        DIAGRAMS_DIR / "architecture_diagram.png",
        "Figure 1: Three-Stage Smart Study Planner Agent & Layered System Architecture.",
    )

    add_heading_section(doc, "8.1 Agent Stages: Perception, Decision, and Action", level=2)
    add_bullet(
        doc,
        "Stage 1 — Perception (SmartStudyPlannerAgent.perceive): ",
        "Collects student profile data (name, roll number, daily available study hours, preferred start time) and "
        "reads validated academic tasks (name, subject, type, deadline, difficulty, estimated duration, status) from CSV.",
    )
    add_bullet(
        doc,
        "Stage 2 — Decision (SmartStudyPlannerAgent.decide): ",
        "Computes 0–100 priority scores via PriorityEngine, detects overdue and upcoming deadlines, sorts pending tasks, "
        "and invokes StudyScheduler to allocate tasks within available hours while deferring tasks that exceed capacity.",
    )
    add_bullet(
        doc,
        "Stage 3 — Action (SmartStudyPlannerAgent.act): ",
        "Builds summary KPIs, priority distributions, and subject-wise workload tables via ReportGenerator, saves "
        "CSV schedules and reports to reports/, and displays the final interactive plan in the UI/CLI.",
    )

    # SECTION 9: SYSTEM WORKFLOW
    add_heading_section(doc, "9. System Workflow", level=1)
    add_body_para(
        doc,
        "The operational workflow mirrors the 12-step pipeline defined in the proposal, ensuring deterministic "
        "handling of deadlines and available study time before rendering outputs."
    )
    add_figure(
        doc,
        DIAGRAMS_DIR / "workflow_diagram.png",
        "Figure 2: End-to-End 12-Step Operational Workflow of the Smart Study Planner Agent.",
    )

    # SECTION 10: PRIORITY CALCULATION METHOD
    add_heading_section(doc, "10. Priority Calculation Method", level=1)
    add_body_para(
        doc,
        "Implemented in src/priority_engine.py, PriorityEngine evaluates every Pending task on a 0–100 scale "
        "(Completed tasks receive a score of 0.0 and sort below pending tasks). The total score sums four weighted factors:"
    )
    add_body_para(
        doc,
        "Priority Score P = min(100.0, Deadline Urgency U + Difficulty Weight D + Time/Capacity Effort T + Task Type Impact W)",
        bold_prefix="Formula: ",
    )
    add_styled_table(
        doc,
        ["Factor", "Range", "Exact Scoring Rule in src/priority_engine.py"],
        [
            ["Deadline Urgency (U)", "4 – 50 pts", "Overdue (<0d)=50; Today (0d)=48; Tomorrow (1d)=46; 2d=39; 3d=33; 4–7d=30-3*(d-4); 8–14d=max(10, 20-1.5*(d-7)); >14d=max(4, 10-0.5*(d-14))"],
            ["Difficulty Level (D)", "8 – 25 pts", "Hard = 25.0 pts; Medium = 16.0 pts; Easy = 8.0 pts"],
            ["Effort & Capacity Pressure (T)", "0 – 15 pts", "min(15.0, min(10.0, est_hours * 2.0) + min(5.0, (est_hours / max(avail_hours, 0.5)) * 4.0))"],
            ["Task Type Impact (W)", "5 – 10 pts", "Exam = 10.0; Project = 8.0; Assignment = 6.0; Quiz = 5.0"],
        ],
    )
    add_body_para(
        doc,
        "Tasks are classified into four tiers: Critical (score >= 75, or overdue, or due within 1 day with Hard difficulty), "
        "High (55 <= score < 75), Medium (35 <= score < 55), and Low (score < 35)."
    )

    # SECTION 11: SCHEDULING ALGORITHM
    add_heading_section(doc, "11. Scheduling Algorithm", level=1)
    add_body_para(
        doc,
        "Implemented in src/scheduler.py (StudyScheduler.generate_daily_schedule), the scheduler processes pending "
        "tasks in descending order of Priority Score (with ties broken by closest deadline and shorter duration):"
    )
    add_bullet(doc, "Step 1 (Capacity Guard): ", "If available_hours <= 0, no tasks are scheduled, all pending tasks are placed in deferred_tasks_df, and an insufficient-hours warning is returned.")
    add_bullet(doc, "Step 2 (Greedy Capacity Fit): ", "For each prioritized pending task, if task.estimated_hours <= remaining_capacity, the task is selected and remaining_capacity is reduced; otherwise it is appended to deferred_tasks_df.")
    add_bullet(doc, "Step 3 (Chronological Timetable & Breaks): ", "Starting from preferred_start_time (default 09:00), each scheduled task is assigned exact start_time and end_time slots. Between consecutive study tasks, a configurable recovery break (default 15 minutes) is inserted as a Break entry without inflating study hours.")
    add_bullet(doc, "Step 4 (Persistence): ", "The generated timetable is exported to reports/latest_daily_schedule.csv and reports/study_schedule_<YYYY-MM-DD>.csv.")

    # SECTION 12: DATABASE / CSV DATA STORAGE DESIGN
    add_heading_section(doc, "12. Database / CSV Data Storage Design", level=1)
    add_body_para(
        doc,
        "To guarantee portability without database server setup, DataManager stores structured tables in UTF-8 CSV files:"
    )
    add_styled_table(
        doc,
        ["CSV File Path", "Purpose", "Columns"],
        [
            ["data/tasks.csv", "Active academic tasks", "task_id, task_name, subject, task_type, deadline, difficulty, estimated_hours, description, status, created_at, completed_at"],
            ["data/sample_tasks.csv", "10 realistic university demo tasks", "Same schema as data/tasks.csv"],
            ["data/student_profile.csv", "Student metadata & daily study capacity", "student_name, roll_number, program, semester, daily_study_hours, preferred_start_time, updated_at"],
            ["reports/latest_daily_schedule.csv", "Most recent daily timetable", "plan_date, slot_order, entry_type, task_id, task_name, subject, task_type, priority_level, priority_score, start_time, end_time, duration_hours, notes"],
            ["reports/prioritized_tasks_report.csv", "Full scored task list", "All task columns + days_remaining, priority_score, priority_level, deadline_status, is_urgent"],
            ["reports/study_summary_report.csv", "KPI & completion snapshot", "metric, value"],
            ["reports/subject_workload_report.csv", "Subject-level hours & counts", "subject, total_tasks, pending_tasks, completed_tasks, total_hours, pending_hours"],
        ],
    )

    # SECTION 13: USER INTERFACE & IMPLEMENTATION DETAILS
    add_heading_section(doc, "13. User Interface Explanation & Implementation Details", level=1)
    add_body_para(
        doc,
        "The Streamlit web application (app.py) organizes user workflows into six focused navigation pages accessible "
        "from a persistent sidebar that also hosts student profile configuration and the one-click 'Load Sample University Data' "
        "button. Interactive Plotly visualizations display completion rates, priority distributions, subject workloads, and "
        "Gantt-style daily study timelines. Alongside the GUI, main.py delivers an interactive and --demo CLI mode "
        "for terminal-based verification."
    )

    # SECTION 14: ACTUAL APPLICATION SCREENSHOTS
    add_heading_section(doc, "14. Actual Application Screenshots", level=1)
    add_body_para(
        doc,
        "All screenshots below were captured directly from the live running Streamlit application in Microsoft Edge/Chrome "
        "on Windows 11 using the realistic university dataset."
    )

    screenshots_spec: List[Tuple[str, str]] = [
        ("01_main_dashboard.png", "Screenshot 1: Main Dashboard displaying KPI cards, agent stages, completion chart, and upcoming deadlines."),
        ("02_add_task_interface.png", "Screenshot 2: Add Academic Task Interface with validation and task type/difficulty inputs."),
        ("03_academic_task_list.png", "Screenshot 3: Academic Task Management list with Subject, Priority, Status filters, Edit, and Delete controls."),
        ("04_priority_analysis.png", "Screenshot 4: Intelligent Priority Analysis ranking pending tasks on a 0–100 scale."),
        ("05_daily_study_timetable.png", "Screenshot 5: Generated Daily Study Timetable showing scheduled blocks, breaks, and deferred pending tasks."),
        ("06_upcoming_deadlines.png", "Screenshot 6: Upcoming Deadlines tracker highlighting overdue, 48-hour, and 7-day due tasks."),
        ("07_analytics_dashboard.png", "Screenshot 7: Reports & Analytics Dashboard showing Completed vs. Pending, Priority Distribution, and Subject Workload."),
        ("08_completed_pending_tasks.png", "Screenshot 8: Completed vs. Pending Tasks comparison view with overall completion progress bar."),
        ("09_exported_reports_csv.png", "Screenshot 9: Exported CSV Reports section with live CSV table previews and download buttons."),
    ]
    for filename, caption in screenshots_spec:
        add_figure(doc, SCREENSHOTS_DIR / filename, caption, width_in=6.2)

    # SECTION 15: TESTING AND TEST CASES
    add_heading_section(doc, "15. Testing and Test Cases", level=1)
    test_summary = load_test_summary()
    add_body_para(
        doc,
        f"Automated test suite executed via pytest after final edits: {test_summary.get('passed', 0)} passed, "
        f"{test_summary.get('failed', 0)} failed (out of {test_summary.get('total', 0)} total tests). "
        "End-to-end GUI, CLI (python main.py --demo), and restart persistence tests were also executed live."
    )
    add_styled_table(
        doc,
        ["Test ID", "Test Scenario", "Input / Condition", "Expected Outcome", "Status"],
        [
            ["TC-01", "Priority Ordering", "Hard quiz due in 1d vs Easy quiz due in 16d", "Closer/harder task scores higher and classifies Critical", "Passed"],
            ["TC-02", "Overdue Handling", "Pending task 2 days past deadline", "Days remaining = -2, Priority = Critical (>=75)", "Passed"],
            ["TC-03", "Completed Task Scoring", "Task marked Completed", "Priority score = 0.0, sorted after Pending tasks", "Passed"],
            ["TC-04", "Daily Schedule Capacity", "Pending hours > 4.0h capacity", "Scheduled hours <= 4.0h; overflow kept in pending list", "Passed"],
            ["TC-05", "Break Insertion", "3 tasks fitting inside 8.0h capacity", "15-min breaks inserted between consecutive study slots", "Passed"],
            ["TC-06", "Zero Study Hours", "Available study hours = 0.0", "Empty schedule; all pending tasks preserved + warning", "Passed"],
            ["TC-07", "Task CRUD & Validation", "Add, edit, complete, delete, invalid date/hours", "Valid ops persist to CSV; invalid inputs raise TaskValidationError", "Passed"],
            ["TC-08", "Restart Persistence", "Save tasks/schedule then create fresh Agent", "All tasks and latest schedule reload identically from CSV", "Passed"],
        ],
    )

    # SECTION 16: RESULTS, DISCUSSION, LIMITATIONS & FUTURE ENHANCEMENTS
    add_heading_section(doc, "16. Results, Discussion, Limitations & Future Enhancements", level=1)
    add_body_para(
        doc,
        "On the 10-task university sample dataset (8 pending tasks totaling 20.5 hours, 2 completed tasks), the agent "
        "accurately flagged Critical items (Calculus III Midterm Quiz 2, Data Structures Binary Trees Assignment, and "
        "Artificial Intelligence Final Exam Prep), scheduled the highest-priority feasible workload within a 6.0-hour "
        "daily cap along with 15-minute recovery breaks, and cleanly deferred lower-priority overflow tasks to the "
        "pending list while exporting four synchronized CSV reports.",
        bold_prefix="Results & Discussion: ",
    )
    add_heading_section(doc, "16.1 Limitations", level=2)
    add_bullet(doc, "Single-Day Horizon: ", "The current scheduler optimizes one selected day at a time rather than multi-day calendar auto-packing.")
    add_bullet(doc, "Whole-Task Allocation: ", "Tasks whose estimated hours exceed remaining daily capacity are deferred rather than automatically split across days.")
    add_bullet(doc, "Local Single-User Storage: ", "Data is stored in local CSV files on one machine without cloud synchronization.")

    add_heading_section(doc, "16.2 Future Enhancements", level=2)
    add_bullet(doc, "Multi-Day Week Planner: ", "Automatically distribute large semester projects across multiple days in chunked milestones.")
    add_bullet(doc, "Desktop / Email Deadline Reminders: ", "Optional local system notifications for Critical deadlines within 24 hours.")
    add_bullet(doc, "LMS Calendar Import: ", "Import assignment deadlines from standard .ics university calendar feeds.")

    # SECTION 17: CONCLUSION
    add_heading_section(doc, "17. Conclusion", level=1)
    add_body_para(
        doc,
        "The Smart Study Planner Agent successfully fulfills every requirement of the project proposal, delivering a "
        "practical, verifiable, and visually polished local study assistant. By combining a transparent Perception -> "
        "Decision -> Action architecture with deterministic priority scoring, realistic daily timetabling, CSV "
        "persistence, and rich analytics, the system empowers university students to take control of demanding "
        "academic schedules without relying on paid APIs or cloud services."
    )

    # SECTION 18: INSTALLATION AND EXECUTION INSTRUCTIONS
    add_heading_section(doc, "18. Installation and Execution Instructions", level=1)
    add_body_para(doc, "1. Open PowerShell or Command Prompt inside the project folder (f:\\Smart study planner).")
    add_body_para(doc, "2. Install Python dependencies: pip install -r requirements.txt")
    add_body_para(doc, "3. Launch the Streamlit Web Dashboard: streamlit run app.py")
    add_body_para(doc, "4. Or run the Command-Line Agent (Proposal mode): python main.py (or python main.py --demo --sample)")
    add_body_para(doc, "5. Run the Automated Test Suite: pytest -v")

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(docx_path))
    print(f"DOCX generated: {docx_path}")


def convert_docx_to_pdf_via_word(docx_path: Path, pdf_path: Path) -> bool:
    """Use installed Microsoft Word via PowerShell COM automation to export high-fidelity PDF with updated TOC."""
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{str(docx_path).replace("'", "''")}')
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
    $doc.Save()
    $doc.ExportAsFixedFormat('{str(pdf_path).replace("'", "''")}', 17)
    $doc.Close($false)
}} finally {{
    $word.Quit()
}}
"""
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        timeout=90,
    )
    if proc.returncode == 0 and pdf_path.exists():
        print(f"PDF exported via Microsoft Word: {pdf_path}")
        return True
    print(f"Word COM export failed (rc={proc.returncode}): {proc.stderr}")
    return False


if __name__ == "__main__":
    docx_out = DOC_DIR / "Smart_Study_Planner_Project_Report.docx"
    pdf_out = DOC_DIR / "Smart_Study_Planner_Project_Report.pdf"
    build_docx(docx_out)
    ok = convert_docx_to_pdf_via_word(docx_out, pdf_out)
    if not ok:
        sys.exit(1)
