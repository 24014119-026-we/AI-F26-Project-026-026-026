"""Smart daily study schedule generator with break management and capacity checking."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Optional

import pandas as pd

from src.data_manager import SCHEDULE_COLUMNS


@dataclass
class ScheduleResult:
    """Structured output returned by StudyScheduler.generate_daily_schedule."""

    plan_date: str
    available_hours: float
    scheduled_study_hours: float
    remaining_hours: float
    break_minutes_total: int
    utilization_pct: float
    schedule_df: pd.DataFrame
    scheduled_tasks_df: pd.DataFrame
    deferred_tasks_df: pd.DataFrame
    insufficient_hours: bool
    message: str


class StudyScheduler:
    """Selects prioritized tasks that fit within available study hours and builds a timetable."""

    @staticmethod
    def _parse_start_datetime(plan_date: date, start_time_str: str) -> datetime:
        """Combine plan_date and HH:MM start time into a datetime object."""
        try:
            parsed_time = datetime.strptime(start_time_str.strip(), "%H:%M").time()
        except ValueError:
            parsed_time = datetime.strptime("09:00", "%H:%M").time()
        return datetime.combine(plan_date, parsed_time)

    def generate_daily_schedule(
        self,
        evaluated_tasks_df: pd.DataFrame,
        plan_date: Optional[date] = None,
        available_hours: float = 6.0,
        start_time: str = "09:00",
        break_minutes: int = 15,
    ) -> ScheduleResult:
        """Build a realistic daily study timetable within available_hours, deferring overflow tasks."""
        target_date = plan_date or date.today()
        plan_date_str = target_date.isoformat()
        capacity = max(0.0, round(float(available_hours), 2))
        break_mins = max(0, int(break_minutes))

        if evaluated_tasks_df.empty:
            empty_sched = pd.DataFrame(columns=SCHEDULE_COLUMNS)
            return ScheduleResult(
                plan_date=plan_date_str,
                available_hours=capacity,
                scheduled_study_hours=0.0,
                remaining_hours=capacity,
                break_minutes_total=0,
                utilization_pct=0.0,
                schedule_df=empty_sched,
                scheduled_tasks_df=evaluated_tasks_df.copy(),
                deferred_tasks_df=evaluated_tasks_df.copy(),
                insufficient_hours=False,
                message="No academic tasks available to schedule.",
            )

        pending_df = evaluated_tasks_df[evaluated_tasks_df["status"] == "Pending"].copy().reset_index(drop=True)
        if pending_df.empty:
            empty_sched = pd.DataFrame(columns=SCHEDULE_COLUMNS)
            return ScheduleResult(
                plan_date=plan_date_str,
                available_hours=capacity,
                scheduled_study_hours=0.0,
                remaining_hours=capacity,
                break_minutes_total=0,
                utilization_pct=0.0,
                schedule_df=empty_sched,
                scheduled_tasks_df=pending_df.copy(),
                deferred_tasks_df=pending_df.copy(),
                insufficient_hours=False,
                message="All academic tasks are already completed!",
            )

        if capacity <= 0.0:
            empty_sched = pd.DataFrame(columns=SCHEDULE_COLUMNS)
            return ScheduleResult(
                plan_date=plan_date_str,
                available_hours=0.0,
                scheduled_study_hours=0.0,
                remaining_hours=0.0,
                break_minutes_total=0,
                utilization_pct=0.0,
                schedule_df=empty_sched,
                scheduled_tasks_df=pending_df.iloc[0:0].copy(),
                deferred_tasks_df=pending_df,
                insufficient_hours=True,
                message=(
                    f"Available study hours are 0.0 hrs. All {len(pending_df)} pending tasks "
                    "remain in the pending list."
                ),
            )

        remaining_capacity = capacity
        selected_indices = []
        deferred_indices = []

        for idx, row in pending_df.iterrows():
            task_hours = round(float(row["estimated_hours"]), 2)
            if task_hours <= remaining_capacity + 1e-9:
                selected_indices.append(idx)
                remaining_capacity = round(max(0.0, remaining_capacity - task_hours), 2)
            else:
                deferred_indices.append(idx)

        scheduled_tasks_df = pending_df.loc[selected_indices].copy().reset_index(drop=True)
        deferred_tasks_df = pending_df.loc[deferred_indices].copy().reset_index(drop=True)

        # Build chronological timetable with short break periods between study sessions
        cursor_dt = self._parse_start_datetime(target_date, start_time)
        schedule_rows = []
        slot_order = 1
        total_break_minutes = 0
        scheduled_study_hours = 0.0

        for pos, (_, task) in enumerate(scheduled_tasks_df.iterrows()):
            dur_hours = round(float(task["estimated_hours"]), 2)
            dur_minutes = int(round(dur_hours * 60))
            end_dt = cursor_dt + timedelta(minutes=dur_minutes)

            schedule_rows.append(
                {
                    "plan_date": plan_date_str,
                    "slot_order": slot_order,
                    "entry_type": "Study",
                    "task_id": task["task_id"],
                    "task_name": task["task_name"],
                    "subject": task["subject"],
                    "task_type": task["task_type"],
                    "priority_level": task.get("priority_level", "Medium"),
                    "priority_score": round(float(task.get("priority_score", 0.0)), 2),
                    "start_time": cursor_dt.strftime("%H:%M"),
                    "end_time": end_dt.strftime("%H:%M"),
                    "duration_hours": dur_hours,
                    "notes": f"Deadline: {task['deadline']} | Difficulty: {task['difficulty']}",
                }
            )
            slot_order += 1
            scheduled_study_hours = round(scheduled_study_hours + dur_hours, 2)
            cursor_dt = end_dt

            # Add a restorative break between consecutive study blocks
            if break_mins > 0 and pos < len(scheduled_tasks_df) - 1:
                break_end_dt = cursor_dt + timedelta(minutes=break_mins)
                schedule_rows.append(
                    {
                        "plan_date": plan_date_str,
                        "slot_order": slot_order,
                        "entry_type": "Break",
                        "task_id": "-",
                        "task_name": "Short Rest & Refresh Break",
                        "subject": "Wellness",
                        "task_type": "Break",
                        "priority_level": "-",
                        "priority_score": 0.0,
                        "start_time": cursor_dt.strftime("%H:%M"),
                        "end_time": break_end_dt.strftime("%H:%M"),
                        "duration_hours": round(break_mins / 60.0, 2),
                        "notes": f"{break_mins}-minute recovery break between sessions",
                    }
                )
                slot_order += 1
                total_break_minutes += break_mins
                cursor_dt = break_end_dt

        schedule_df = pd.DataFrame(schedule_rows, columns=SCHEDULE_COLUMNS)
        utilization = round((scheduled_study_hours / capacity) * 100.0, 1) if capacity > 0 else 0.0
        insufficient = len(deferred_tasks_df) > 0

        if scheduled_tasks_df.empty and insufficient:
            min_needed = float(pending_df["estimated_hours"].min())
            msg = (
                f"Insufficient available hours ({capacity:.1f}h) for any pending task "
                f"(shortest task needs {min_needed:.1f}h). All {len(deferred_tasks_df)} tasks remain pending."
            )
        elif insufficient:
            msg = (
                f"Scheduled {len(scheduled_tasks_df)} feasible prioritized task(s) using "
                f"{scheduled_study_hours:.1f}h of {capacity:.1f}h available. "
                f"{len(deferred_tasks_df)} task(s) kept in pending list."
            )
        else:
            msg = (
                f"Scheduled all {len(scheduled_tasks_df)} pending task(s) within "
                f"{scheduled_study_hours:.1f}h of {capacity:.1f}h available."
            )

        return ScheduleResult(
            plan_date=plan_date_str,
            available_hours=capacity,
            scheduled_study_hours=scheduled_study_hours,
            remaining_hours=remaining_capacity,
            break_minutes_total=total_break_minutes,
            utilization_pct=utilization,
            schedule_df=schedule_df,
            scheduled_tasks_df=scheduled_tasks_df,
            deferred_tasks_df=deferred_tasks_df,
            insufficient_hours=insufficient,
            message=msg,
        )
