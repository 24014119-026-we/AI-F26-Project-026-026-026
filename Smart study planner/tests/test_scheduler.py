"""Automated tests for StudyScheduler timetable generation and capacity constraints."""

from datetime import date, timedelta

import pandas as pd

from src.priority_engine import PriorityEngine
from src.scheduler import StudyScheduler


def _sample_evaluated_df(ref: date) -> pd.DataFrame:
    raw = pd.DataFrame(
        [
            {
                "task_id": "TSK-001",
                "task_name": "Calculus Quiz",
                "subject": "Math",
                "task_type": "Quiz",
                "deadline": (ref + timedelta(days=1)).isoformat(),
                "difficulty": "Hard",
                "estimated_hours": 2.0,
                "description": "",
                "status": "Pending",
            },
            {
                "task_id": "TSK-002",
                "task_name": "AI Exam Prep",
                "subject": "AI",
                "task_type": "Exam",
                "deadline": (ref + timedelta(days=2)).isoformat(),
                "difficulty": "Hard",
                "estimated_hours": 3.5,
                "description": "",
                "status": "Pending",
            },
            {
                "task_id": "TSK-003",
                "task_name": "Networks Lab",
                "subject": "Networks",
                "task_type": "Assignment",
                "deadline": (ref + timedelta(days=5)).isoformat(),
                "difficulty": "Easy",
                "estimated_hours": 1.5,
                "description": "",
                "status": "Pending",
            },
        ]
    )
    return PriorityEngine().evaluate_tasks(raw, available_hours=4.0, reference_date=ref)


def test_schedule_respects_available_hours_and_defers_overflow() -> None:
    ref = date(2026, 12, 17)
    evaluated = _sample_evaluated_df(ref)
    result = StudyScheduler().generate_daily_schedule(
        evaluated_tasks_df=evaluated,
        plan_date=ref,
        available_hours=4.0,
        start_time="09:00",
        break_minutes=15,
    )
    assert result.scheduled_study_hours <= 4.0
    assert result.insufficient_hours is True
    assert len(result.deferred_tasks_df) >= 1
    assert set(result.scheduled_tasks_df["task_id"]).isdisjoint(set(result.deferred_tasks_df["task_id"]))


def test_schedule_includes_breaks_between_multiple_tasks() -> None:
    ref = date(2026, 12, 17)
    evaluated = _sample_evaluated_df(ref)
    result = StudyScheduler().generate_daily_schedule(
        evaluated_tasks_df=evaluated,
        plan_date=ref,
        available_hours=8.0,
        start_time="09:00",
        break_minutes=15,
    )
    assert result.insufficient_hours is False
    assert len(result.scheduled_tasks_df) == 3
    breaks = result.schedule_df[result.schedule_df["entry_type"] == "Break"]
    assert len(breaks) == 2
    assert result.break_minutes_total == 30


def test_zero_available_hours_keeps_all_tasks_pending() -> None:
    ref = date(2026, 12, 17)
    evaluated = _sample_evaluated_df(ref)
    result = StudyScheduler().generate_daily_schedule(
        evaluated_tasks_df=evaluated,
        plan_date=ref,
        available_hours=0.0,
    )
    assert result.scheduled_study_hours == 0.0
    assert result.schedule_df.empty
    assert len(result.deferred_tasks_df) == 3
    assert result.insufficient_hours is True
