"""Academic task CRUD, validation, and filtering for Smart Study Planner Agent."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

import pandas as pd

from src.data_manager import DataManager, TASK_COLUMNS

VALID_TASK_TYPES = ("Assignment", "Quiz", "Exam", "Project")
VALID_DIFFICULTIES = ("Easy", "Medium", "Hard")
VALID_STATUSES = ("Pending", "Completed")


class TaskValidationError(ValueError):
    """Raised when academic task fields fail validation."""


class TaskManager:
    """Manages academic task creation, updates, deletion, status toggling, and filtering."""

    def __init__(self, data_manager: Optional[DataManager] = None) -> None:
        self.data_manager = data_manager or DataManager()

    @staticmethod
    def validate_task_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize academic task input fields."""
        task_name = str(payload.get("task_name", "")).strip()
        if not task_name:
            raise TaskValidationError("Task name is required.")

        subject = str(payload.get("subject", "")).strip()
        if not subject:
            raise TaskValidationError("Subject name is required.")

        task_type = str(payload.get("task_type", "Assignment")).strip().title()
        if task_type not in VALID_TASK_TYPES:
            raise TaskValidationError(
                f"Invalid task type '{task_type}'. Must be one of: {', '.join(VALID_TASK_TYPES)}."
            )

        deadline_raw = payload.get("deadline", "")
        if isinstance(deadline_raw, datetime):
            deadline_date = deadline_raw.date()
        elif isinstance(deadline_raw, date):
            deadline_date = deadline_raw
        else:
            deadline_str = str(deadline_raw).strip()
            try:
                deadline_date = date.fromisoformat(deadline_str)
            except ValueError as exc:
                raise TaskValidationError(
                    f"Invalid deadline '{deadline_raw}'. Use YYYY-MM-DD format."
                ) from exc

        difficulty = str(payload.get("difficulty", "Medium")).strip().title()
        if difficulty not in VALID_DIFFICULTIES:
            raise TaskValidationError(
                f"Invalid difficulty '{difficulty}'. Must be one of: {', '.join(VALID_DIFFICULTIES)}."
            )

        try:
            estimated_hours = float(payload.get("estimated_hours", 0))
        except (TypeError, ValueError) as exc:
            raise TaskValidationError("Estimated completion time must be a valid number.") from exc

        if estimated_hours <= 0 or estimated_hours > 100:
            raise TaskValidationError("Estimated completion time must be between 0.25 and 100 hours.")

        status = str(payload.get("status", "Pending")).strip().title()
        if status not in VALID_STATUSES:
            raise TaskValidationError(
                f"Invalid status '{status}'. Must be one of: {', '.join(VALID_STATUSES)}."
            )

        description = str(payload.get("description", "")).strip()

        return {
            "task_name": task_name,
            "subject": subject,
            "task_type": task_type,
            "deadline": deadline_date.isoformat(),
            "difficulty": difficulty,
            "estimated_hours": round(estimated_hours, 2),
            "description": description,
            "status": status,
        }

    def get_all_tasks(self) -> pd.DataFrame:
        """Return all persisted tasks."""
        return self.data_manager.load_tasks()

    def _generate_next_id(self, df: pd.DataFrame) -> str:
        """Generate the next sequential task ID like TSK-011."""
        if df.empty or "task_id" not in df.columns:
            return "TSK-001"
        max_num = 0
        for raw_id in df["task_id"].astype(str):
            if raw_id.startswith("TSK-"):
                suffix = raw_id.split("-", 1)[1]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"TSK-{max_num + 1:03d}"

    def add_task(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate, assign an ID, and persist a new academic task."""
        cleaned = self.validate_task_payload(payload)
        df = self.get_all_tasks()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_task = {
            "task_id": self._generate_next_id(df),
            **cleaned,
            "created_at": now_str,
            "completed_at": now_str if cleaned["status"] == "Completed" else "",
        }
        updated_df = pd.concat([df, pd.DataFrame([new_task], columns=TASK_COLUMNS)], ignore_index=True)
        self.data_manager.save_tasks(updated_df)
        return new_task

    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing task by ID and persist changes."""
        df = self.get_all_tasks()
        matches = df.index[df["task_id"] == task_id].tolist()
        if not matches:
            raise KeyError(f"Task '{task_id}' not found.")

        idx = matches[0]
        existing = df.loc[idx].to_dict()
        merged = {**existing, **updates}
        cleaned = self.validate_task_payload(merged)

        for key, value in cleaned.items():
            df.at[idx, key] = value

        if cleaned["status"] == "Completed" and not str(df.at[idx, "completed_at"]).strip():
            df.at[idx, "completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif cleaned["status"] == "Pending":
            df.at[idx, "completed_at"] = ""

        self.data_manager.save_tasks(df)
        return df.loc[idx].to_dict()

    def delete_task(self, task_id: str) -> bool:
        """Delete a task by ID. Returns True if deleted, False if not found."""
        df = self.get_all_tasks()
        if df.empty or task_id not in set(df["task_id"].astype(str)):
            return False
        updated = df[df["task_id"] != task_id].reset_index(drop=True)
        self.data_manager.save_tasks(updated)
        return True

    def mark_task_status(self, task_id: str, status: str) -> Dict[str, Any]:
        """Mark a task as Completed or Pending."""
        normalized = status.strip().title()
        if normalized not in VALID_STATUSES:
            raise TaskValidationError(f"Invalid status '{status}'.")
        return self.update_task(task_id, {"status": normalized})

    def filter_tasks(
        self,
        df: Optional[pd.DataFrame] = None,
        subject: str = "All",
        priority_level: str = "All",
        status: str = "All",
        task_type: str = "All",
        search_query: str = "",
    ) -> pd.DataFrame:
        """Filter tasks by subject, priority level, status, task type, and search keyword."""
        result = (df if df is not None else self.get_all_tasks()).copy()
        if result.empty:
            return result

        if subject and subject != "All":
            result = result[result["subject"] == subject]
        if status and status != "All":
            result = result[result["status"] == status]
        if task_type and task_type != "All":
            result = result[result["task_type"] == task_type]
        if priority_level and priority_level != "All" and "priority_level" in result.columns:
            result = result[result["priority_level"] == priority_level]
        if search_query.strip():
            q = search_query.strip().lower()
            mask = (
                result["task_name"].astype(str).str.lower().str.contains(q, regex=False)
                | result["subject"].astype(str).str.lower().str.contains(q, regex=False)
                | result["description"].astype(str).str.lower().str.contains(q, regex=False)
            )
            result = result[mask]

        return result.reset_index(drop=True)

    def get_subjects(self) -> List[str]:
        """Return sorted list of unique subjects present in tasks."""
        df = self.get_all_tasks()
        if df.empty:
            return []
        return sorted(df["subject"].dropna().astype(str).unique().tolist())
