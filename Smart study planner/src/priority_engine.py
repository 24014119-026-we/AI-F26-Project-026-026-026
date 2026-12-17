"""Priority calculation and deadline urgency analysis for Smart Study Planner Agent."""

from __future__ import annotations

from datetime import date
from typing import Optional, Tuple

import pandas as pd

DIFFICULTY_WEIGHTS = {
    "Hard": 25.0,
    "Medium": 16.0,
    "Easy": 8.0,
}

TASK_TYPE_WEIGHTS = {
    "Exam": 10.0,
    "Project": 8.0,
    "Assignment": 6.0,
    "Quiz": 5.0,
}


class PriorityEngine:
    """Computes transparent priority scores and deadline urgency classifications."""

    @staticmethod
    def deadline_urgency_score(days_remaining: int) -> float:
        """Return urgency points (0-50) where closer or overdue deadlines score highest."""
        if days_remaining < 0:
            return 50.0
        if days_remaining == 0:
            return 48.0
        if days_remaining == 1:
            return 46.0
        if days_remaining == 2:
            return 39.0
        if days_remaining == 3:
            return 33.0
        if days_remaining <= 7:
            return round(30.0 - (days_remaining - 4) * 3.0, 2)
        if days_remaining <= 14:
            return round(max(10.0, 20.0 - (days_remaining - 7) * 1.5), 2)
        return round(max(4.0, 10.0 - (days_remaining - 14) * 0.5), 2)

    @staticmethod
    def time_effort_score(estimated_hours: float, available_hours: float) -> float:
        """Return effort & capacity pressure points (0-15) based on duration vs daily capacity."""
        hours = max(0.25, float(estimated_hours))
        capacity = max(0.5, float(available_hours))
        duration_component = min(10.0, hours * 2.0)
        pressure_component = min(5.0, (hours / capacity) * 4.0)
        return round(min(15.0, duration_component + pressure_component), 2)

    @staticmethod
    def classify_priority_level(score: float, days_remaining: int, difficulty: str) -> str:
        """Map numeric priority score and deadline proximity to Critical/High/Medium/Low."""
        if score >= 75.0 or days_remaining < 0 or (days_remaining <= 1 and difficulty == "Hard"):
            return "Critical"
        if score >= 55.0:
            return "High"
        if score >= 35.0:
            return "Medium"
        return "Low"

    @staticmethod
    def deadline_status_label(days_remaining: int, status: str) -> str:
        """Return human-readable deadline countdown label."""
        if status == "Completed":
            return "Completed"
        if days_remaining < 0:
            return f"Overdue ({abs(days_remaining)}d)"
        if days_remaining == 0:
            return "Due Today"
        if days_remaining == 1:
            return "Due Tomorrow"
        if days_remaining <= 3:
            return f"Urgent ({days_remaining}d left)"
        return f"{days_remaining}d remaining"

    def score_task(
        self,
        deadline_str: str,
        difficulty: str,
        estimated_hours: float,
        task_type: str = "Assignment",
        status: str = "Pending",
        available_hours: float = 6.0,
        reference_date: Optional[date] = None,
    ) -> Tuple[float, str, int, str]:
        """Calculate (priority_score, priority_level, days_remaining, deadline_status) for one task."""
        ref = reference_date or date.today()
        deadline_date = date.fromisoformat(str(deadline_str).strip())
        days_remaining = (deadline_date - ref).days

        if status == "Completed":
            return 0.0, "Low", days_remaining, "Completed"

        urgency = self.deadline_urgency_score(days_remaining)
        diff_score = DIFFICULTY_WEIGHTS.get(str(difficulty).strip().title(), 16.0)
        effort_score = self.time_effort_score(estimated_hours, available_hours)
        type_score = TASK_TYPE_WEIGHTS.get(str(task_type).strip().title(), 6.0)

        total_score = round(min(100.0, urgency + diff_score + effort_score + type_score), 2)
        level = self.classify_priority_level(total_score, days_remaining, str(difficulty).strip().title())
        deadline_label = self.deadline_status_label(days_remaining, status)
        return total_score, level, days_remaining, deadline_label

    def evaluate_tasks(
        self,
        tasks_df: pd.DataFrame,
        available_hours: float = 6.0,
        reference_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """Score, enrich, and sort all tasks by status (Pending first), priority score, and deadline."""
        if tasks_df.empty:
            out = tasks_df.copy()
            for col in ("days_remaining", "priority_score", "priority_level", "deadline_status", "is_urgent"):
                out[col] = pd.Series(dtype="object")
            return out

        ref = reference_date or date.today()
        enriched = tasks_df.copy()
        scores = []
        levels = []
        days_list = []
        labels = []
        urgent_flags = []

        for _, row in enriched.iterrows():
            score, level, days_left, label = self.score_task(
                deadline_str=row["deadline"],
                difficulty=row["difficulty"],
                estimated_hours=float(row["estimated_hours"]),
                task_type=row["task_type"],
                status=row["status"],
                available_hours=available_hours,
                reference_date=ref,
            )
            scores.append(score)
            levels.append(level)
            days_list.append(days_left)
            labels.append(label)
            urgent_flags.append(
                row["status"] == "Pending" and (level in ("Critical", "High") or days_left <= 3)
            )

        enriched["days_remaining"] = days_list
        enriched["priority_score"] = scores
        enriched["priority_level"] = levels
        enriched["deadline_status"] = labels
        enriched["is_urgent"] = urgent_flags

        # Sort Pending tasks ahead of Completed; highest priority_score first, then closest deadline
        enriched["_status_rank"] = enriched["status"].apply(lambda s: 0 if s == "Pending" else 1)
        enriched = enriched.sort_values(
            by=["_status_rank", "priority_score", "days_remaining", "estimated_hours"],
            ascending=[True, False, True, True],
        ).drop(columns=["_status_rank"]).reset_index(drop=True)
        return enriched

    def get_upcoming_deadlines(
        self,
        evaluated_df: pd.DataFrame,
        within_days: int = 7,
    ) -> pd.DataFrame:
        """Return pending tasks whose deadlines fall within the next N days (including overdue)."""
        if evaluated_df.empty:
            return evaluated_df.copy()
        pending = evaluated_df[evaluated_df["status"] == "Pending"].copy()
        upcoming = pending[pending["days_remaining"] <= within_days].sort_values(
            by=["days_remaining", "priority_score"], ascending=[True, False]
        )
        return upcoming.reset_index(drop=True)
