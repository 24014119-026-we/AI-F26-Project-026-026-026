# Smart Study Planner Agent

An intelligent local Python & Streamlit agent that analyzes university students' assignments, quizzes, exams, projects, deadlines, difficulty levels, and available daily study hours — then automatically generates a prioritized daily study timetable, tracks progress, and exports CSV reports.

Built strictly for **100% local execution** with **zero paid APIs**, **zero API keys**, and **no cloud dependencies**.

---

## Key Features

- **Three-Stage Intelligent Agent (`src/agent.py`)**:
  1. **Perception**: Collects student profile, academic tasks, deadlines, difficulty levels, estimated completion hours, and daily available study hours.
  2. **Decision**: Computes deterministic 0–100 priority scores (`Critical`, `High`, `Medium`, `Low`), identifies urgent/overdue deadlines, and fits tasks into daily capacity with break periods while keeping overflow tasks pending.
  3. **Action**: Produces prioritized task lists, chronological daily timetables, analytics dashboards, and persistent CSV reports.
- **Interactive Streamlit Web Dashboard (`app.py`)**:
  - **Main Dashboard**: KPI cards, completion & priority charts, upcoming deadlines, and daily focus summary.
  - **Add Academic Task**: Validated entry form for Assignments, Quizzes, Exams, and Projects.
  - **Task Management**: Filter by subject, priority, status, and keyword; edit tasks; mark completed/reopen; delete tasks; inspect Completed vs. Pending views.
  - **Priority & Deadlines**: Transparent scoring breakdown and urgent deadline countdown tracker.
  - **Daily Study Planner**: Select date, available hours, start time, and break duration to generate a Plotly timeline and downloadable CSV timetable.
  - **Reports & Analytics**: Subject-wise workload, priority distribution, completed vs. pending metrics, and one-click CSV report exports.
- **Command-Line Interface (`main.py`)**: Interactive terminal mode (`python main.py`) and instant demonstration mode (`python main.py --demo`).
- **Realistic University Sample Dataset**: 10 pre-built university tasks in `data/sample_tasks.csv` covering assignments, quizzes, an exam, and a semester project.

---

## Technology Stack

- **Language**: Python 3.14
- **Data Processing**: Pandas
- **Date & Time Handling**: Python `datetime`
- **Data Storage**: Local CSV files
- **User Interface**: Streamlit + Python CLI
- **Visualization**: Plotly
- **Automated Testing**: `pytest`
- **Documentation & Presentation**: `python-docx`, PDF, `python-pptx`, Matplotlib

---

## Project Structure

```text
Smart study planner/
├── app.py                              # Streamlit web dashboard
├── main.py                             # CLI entry point (interactive & --demo)
├── requirements.txt                    # Python dependencies
├── README.md                           # Project documentation
├── src/
│   ├── __init__.py
│   ├── agent.py                        # Perception -> Decision -> Action orchestrator
│   ├── priority_engine.py              # Priority calculation & deadline analysis
│   ├── scheduler.py                    # Smart daily study timetable generator
│   ├── task_manager.py                 # Task CRUD, validation, filtering
│   ├── data_manager.py                 # CSV persistence & sample dataset loader
│   └── report_generator.py             # Analytics metrics & CSV report exporter
├── data/
│   ├── sample_tasks.csv                # Realistic university sample dataset
│   ├── tasks.csv                       # Active persisted tasks
│   └── student_profile.csv             # Persisted student profile & study hours
├── reports/                            # Exported daily schedules & CSV reports
├── tests/
│   ├── test_priority.py
│   ├── test_scheduler.py
│   ├── test_task_manager.py
│   └── test_agent_and_data.py
├── screenshots/                        # Genuine screenshots from running app
├── documentation/
│   ├── diagrams/                       # Architecture & workflow diagrams
│   ├── Smart_Study_Planner_Project_Report.docx
│   └── Smart_Study_Planner_Project_Report.pdf
└── presentation/
    └── Smart_Study_Planner_Presentation.pptx
```

---

## Installation & Execution

1. **Navigate to the project directory**:
   ```powershell
   cd "f:\Smart study planner"
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Run the Streamlit Web Application**:
   ```powershell
   streamlit run app.py
   ```
   Open the local URL displayed in the terminal (typically `http://localhost:8501`).

4. **Run the Command-Line Interface (CLI)**:
   ```powershell
   # Interactive CLI mode (as specified in project proposal)
   python main.py

   # Non-interactive demo with sample tasks and 6.0 daily hours
   python main.py --demo --sample --hours 6.0
   ```

---

## Sample Demonstration

On first launch (or by clicking **Load Sample University Data** in the sidebar), the application loads 10 realistic university tasks spanning Mathematics, Data Structures, Artificial Intelligence, Operating Systems, Database Systems, Software Engineering, Computer Networks, Web Engineering, and Programming Fundamentals (including Assignments, Quizzes, a Final Exam, and a Semester Project).

With a default capacity of **6.0 study hours/day**, the agent schedules top-priority urgent tasks with 15-minute breaks and keeps lower-priority overflow tasks in the **Remaining Pending List**.

---

## Running Automated Tests

Execute the full `pytest` suite from the project root:

```powershell
pytest -v
```

Tests verify priority ordering, overdue detection, daily capacity limits, break insertion, insufficient-hour deferral, task validation/CRUD, CSV persistence across simulated restarts, and CSV report generation.

---

## CSV Data Storage Details

- `data/tasks.csv`: Stores all active academic tasks (`task_id`, `task_name`, `subject`, `task_type`, `deadline`, `difficulty`, `estimated_hours`, `description`, `status`, `created_at`, `completed_at`).
- `data/student_profile.csv`: Stores student name, roll number, program, semester, daily available study hours, and preferred start time.
- `reports/latest_daily_schedule.csv`: Latest generated daily timetable with study blocks and break slots.
- `reports/prioritized_tasks_report.csv`: Complete task table enriched with priority scores and deadline labels.
- `reports/study_summary_report.csv` & `reports/subject_workload_report.csv`: Summary KPIs and per-subject workload hours.

---

## Application Screenshots

Genuine screenshots captured from the live running Streamlit application are saved in [`screenshots/`](screenshots/):

- `01_main_dashboard.png` — Main Dashboard
- `02_add_task_interface.png` — Add Academic Task Interface
- `03_academic_task_list.png` — Academic Task Management & Filters
- `04_priority_analysis.png` — Intelligent Priority Analysis
- `05_daily_study_timetable.png` — Generated Daily Study Timetable
- `06_upcoming_deadlines.png` — Upcoming Deadlines Tracker
- `07_analytics_dashboard.png` — Reports & Analytics Dashboard
- `08_completed_pending_tasks.png` — Completed vs. Pending Tasks
- `09_exported_reports_csv.png` — Exported CSV Reports & Output Preview

---

## Team Members & Responsibilities

| Name | Roll Number | GitHub | Responsibility |
|---|---|---|---|
| **Tayyab Ali** | 24014119-026 | — | Student information & academic task collection |
| **Hussnain** | 24014119-028 | — | Priority calculation & deadline analysis |
| **Hassan Jamil** | 24014119-039 | `24014119-026-we` | Daily study schedule generation & reporting |

*All team members collaborated on automated testing, documentation, README, `requirements.txt`, and final quality assurance.*
