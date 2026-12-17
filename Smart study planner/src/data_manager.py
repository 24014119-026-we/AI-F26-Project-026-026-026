"""CSV data persistence and sample dataset management for Smart Study Planner Agent."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

TASK_COLUMNS = [
    "task_id",
    "task_name",
    "subject",
    "task_type",
    "deadline",
    "difficulty",
    "estimated_hours",
    "description",
    "status",
    "created_at",
    "completed_at",
]

PROFILE_COLUMNS = [
    "student_name",
    "roll_number",
    "program",
    "semester",
    "daily_study_hours",
    "preferred_start_time",
    "updated_at",
]

SCHEDULE_COLUMNS = [
    "plan_date",
    "slot_order",
    "entry_type",
    "task_id",
    "task_name",
    "subject",
    "task_type",
    "priority_level",
    "priority_score",
    "start_time",
    "end_time",
    "duration_hours",
    "notes",
]


def build_default_sample_tasks(reference_date: Optional[date] = None) -> pd.DataFrame:
    """Create a realistic university-level sample task dataset anchored to reference_date."""
    ref = reference_date or date.today()
    rows = [
        {
            "task_id": "TSK-001",
            "task_name": "Calculus III Midterm Quiz 2",
            "subject": "Mathematics",
            "task_type": "Quiz",
            "deadline": (ref + timedelta(days=1)).isoformat(),
            "difficulty": "Hard",
            "estimated_hours": 2.0,
            "description": "Multivariable partial derivatives, gradients, and directional optimization problems.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=3)).isoformat()} 09:30:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-002",
            "task_name": "Data Structures Binary Trees Assignment",
            "subject": "Data Structures",
            "task_type": "Assignment",
            "deadline": (ref + timedelta(days=2)).isoformat(),
            "difficulty": "Hard",
            "estimated_hours": 3.0,
            "description": "Implement AVL tree insertion, deletion, and level-order traversal in Python.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=4)).isoformat()} 11:15:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-003",
            "task_name": "Artificial Intelligence Final Exam Prep",
            "subject": "Artificial Intelligence",
            "task_type": "Exam",
            "deadline": (ref + timedelta(days=3)).isoformat(),
            "difficulty": "Hard",
            "estimated_hours": 4.0,
            "description": "Review search algorithms (A*, Minimax), constraint satisfaction, and Bayes nets.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=5)).isoformat()} 14:00:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-004",
            "task_name": "Operating Systems Process Scheduling Quiz",
            "subject": "Operating Systems",
            "task_type": "Quiz",
            "deadline": (ref + timedelta(days=4)).isoformat(),
            "difficulty": "Medium",
            "estimated_hours": 1.5,
            "description": "Practice CPU scheduling Gantt charts: SJF, SRTF, Round Robin, and MLFQ.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=2)).isoformat()} 16:20:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-005",
            "task_name": "Database Systems SQL Normalization Assignment",
            "subject": "Database Systems",
            "task_type": "Assignment",
            "deadline": (ref + timedelta(days=5)).isoformat(),
            "difficulty": "Medium",
            "estimated_hours": 2.5,
            "description": "Convert ER schemas to 3NF/BCNF and write complex JOIN/GROUP BY queries.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=3)).isoformat()} 10:00:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-006",
            "task_name": "Software Engineering Semester Project",
            "subject": "Software Engineering",
            "task_type": "Project",
            "deadline": (ref + timedelta(days=9)).isoformat(),
            "difficulty": "Hard",
            "estimated_hours": 5.0,
            "description": "Complete UML diagrams, test suite documentation, and sprint integration module.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=7)).isoformat()} 13:45:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-007",
            "task_name": "Computer Networks Subnetting Lab",
            "subject": "Computer Networks",
            "task_type": "Assignment",
            "deadline": (ref + timedelta(days=7)).isoformat(),
            "difficulty": "Easy",
            "estimated_hours": 1.5,
            "description": "Calculate VLSM subnets and verify routing tables for campus topology.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=2)).isoformat()} 15:10:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-008",
            "task_name": "Web Engineering Responsive UI Reading",
            "subject": "Web Engineering",
            "task_type": "Quiz",
            "deadline": (ref + timedelta(days=15)).isoformat(),
            "difficulty": "Easy",
            "estimated_hours": 1.0,
            "description": "Review CSS Flexbox, Grid layout principles, and accessibility checklist.",
            "status": "Pending",
            "created_at": f"{(ref - timedelta(days=1)).isoformat()} 17:00:00",
            "completed_at": "",
        },
        {
            "task_id": "TSK-009",
            "task_name": "Discrete Mathematics Graph Theory Quiz 1",
            "subject": "Mathematics",
            "task_type": "Quiz",
            "deadline": (ref - timedelta(days=1)).isoformat(),
            "difficulty": "Medium",
            "estimated_hours": 1.0,
            "description": "Eulerian paths, Hamiltonian cycles, and planar graph properties.",
            "status": "Completed",
            "created_at": f"{(ref - timedelta(days=6)).isoformat()} 08:30:00",
            "completed_at": f"{(ref - timedelta(days=2)).isoformat()} 19:45:00",
        },
        {
            "task_id": "TSK-010",
            "task_name": "Python Programming File Handling Lab",
            "subject": "Programming Fundamentals",
            "task_type": "Assignment",
            "deadline": (ref - timedelta(days=2)).isoformat(),
            "difficulty": "Easy",
            "estimated_hours": 1.5,
            "description": "Build CSV reader/writer utility with exception handling and unit checks.",
            "status": "Completed",
            "created_at": f"{(ref - timedelta(days=8)).isoformat()} 09:00:00",
            "completed_at": f"{(ref - timedelta(days=3)).isoformat()} 18:10:00",
        },
    ]
    return pd.DataFrame(rows, columns=TASK_COLUMNS)


class DataManager:
    """Handles reading and writing CSV files for tasks, profiles, schedules, and reports."""

    def __init__(self, base_dir: Optional[Path | str] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).resolve().parent.parent
        self.data_dir = self.base_dir / "data"
        self.reports_dir = self.base_dir / "reports"
        self.tasks_file = self.data_dir / "tasks.csv"
        self.sample_tasks_file = self.data_dir / "sample_tasks.csv"
        self.profile_file = self.data_dir / "student_profile.csv"
        self.schedule_file = self.reports_dir / "latest_daily_schedule.csv"
        self.ensure_directories()

    def ensure_directories(self) -> None:
        """Create required data and reports directories if they do not exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def ensure_sample_file(self, reference_date: Optional[date] = None) -> Path:
        """Create data/sample_tasks.csv if missing and return its path."""
        if not self.sample_tasks_file.exists():
            df = build_default_sample_tasks(reference_date=reference_date)
            df.to_csv(self.sample_tasks_file, index=False)
        return self.sample_tasks_file

    def load_tasks(self) -> pd.DataFrame:
        """Load active tasks from CSV, returning an empty normalized DataFrame if none exist."""
        if not self.tasks_file.exists():
            return pd.DataFrame(columns=TASK_COLUMNS)

        df = pd.read_csv(self.tasks_file, dtype=str, keep_default_na=False)
        for col in TASK_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[TASK_COLUMNS].copy()
        if not df.empty:
            df["estimated_hours"] = pd.to_numeric(df["estimated_hours"], errors="coerce").fillna(1.0)
        return df

    def save_tasks(self, df: pd.DataFrame) -> Path:
        """Persist task DataFrame to data/tasks.csv."""
        self.ensure_directories()
        out = df.copy()
        for col in TASK_COLUMNS:
            if col not in out.columns:
                out[col] = ""
        out = out[TASK_COLUMNS]
        out.to_csv(self.tasks_file, index=False)
        return self.tasks_file

    def load_sample_tasks(self, save_as_active: bool = True, refresh_dates: bool = True) -> pd.DataFrame:
        """Load sample university tasks, optionally refreshing relative deadlines and saving to tasks.csv."""
        if refresh_dates or not self.sample_tasks_file.exists():
            df = build_default_sample_tasks()
            df.to_csv(self.sample_tasks_file, index=False)
        else:
            df = pd.read_csv(self.sample_tasks_file, dtype=str, keep_default_na=False)
            df["estimated_hours"] = pd.to_numeric(df["estimated_hours"], errors="coerce").fillna(1.0)

        if save_as_active:
            self.save_tasks(df)
        return df

    def load_student_profile(self) -> Dict[str, Any]:
        """Load student profile settings from CSV or return sensible defaults."""
        default_profile: Dict[str, Any] = {
            "student_name": "Hassan Jamil",
            "roll_number": "24014119-039",
            "program": "BS Computer Science",
            "semester": "5th Semester",
            "daily_study_hours": 6.0,
            "preferred_start_time": "09:00",
            "updated_at": date.today().isoformat(),
        }
        if not self.profile_file.exists():
            self.save_student_profile(default_profile)
            return default_profile

        df = pd.read_csv(self.profile_file, dtype=str, keep_default_na=False)
        if df.empty:
            return default_profile

        row = df.iloc[0].to_dict()
        try:
            row["daily_study_hours"] = float(row.get("daily_study_hours", 6.0))
        except (TypeError, ValueError):
            row["daily_study_hours"] = 6.0
        for k, v in default_profile.items():
            if k not in row or row[k] == "":
                row[k] = v
        return row

    def save_student_profile(self, profile: Dict[str, Any]) -> Path:
        """Save student profile settings to data/student_profile.csv."""
        self.ensure_directories()
        record = {
            "student_name": str(profile.get("student_name", "Student")).strip() or "Student",
            "roll_number": str(profile.get("roll_number", "")).strip(),
            "program": str(profile.get("program", "BS Computer Science")).strip(),
            "semester": str(profile.get("semester", "")).strip(),
            "daily_study_hours": float(profile.get("daily_study_hours", 6.0)),
            "preferred_start_time": str(profile.get("preferred_start_time", "09:00")).strip() or "09:00",
            "updated_at": date.today().isoformat(),
        }
        pd.DataFrame([record], columns=PROFILE_COLUMNS).to_csv(self.profile_file, index=False)
        return self.profile_file

    def save_schedule(self, schedule_df: pd.DataFrame, plan_date: Optional[str] = None) -> Path:
        """Save generated daily timetable to reports/latest_daily_schedule.csv and a dated CSV."""
        self.ensure_directories()
        out = schedule_df.copy()
        for col in SCHEDULE_COLUMNS:
            if col not in out.columns:
                out[col] = ""
        out = out[SCHEDULE_COLUMNS]
        out.to_csv(self.schedule_file, index=False)

        if plan_date:
            dated_path = self.reports_dir / f"study_schedule_{plan_date}.csv"
            out.to_csv(dated_path, index=False)
        return self.schedule_file

    def load_latest_schedule(self) -> pd.DataFrame:
        """Load the most recently saved daily schedule CSV."""
        if not self.schedule_file.exists():
            return pd.DataFrame(columns=SCHEDULE_COLUMNS)
        df = pd.read_csv(self.schedule_file, dtype=str, keep_default_na=False)
        if not df.empty:
            df["duration_hours"] = pd.to_numeric(df["duration_hours"], errors="coerce").fillna(0.0)
            df["priority_score"] = pd.to_numeric(df["priority_score"], errors="coerce").fillna(0.0)
        return df
