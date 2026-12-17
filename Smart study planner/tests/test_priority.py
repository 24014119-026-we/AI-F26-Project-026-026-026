"""Automated tests for PriorityEngine and deadline urgency analysis."""

from datetime import date, timedelta

import pandas as pd

from src.priority_engine import PriorityEngine


def test_closer_deadline_and_higher_difficulty_yield_higher_priority() -> None:
    engine = PriorityEngine()
    ref = date(2026, 12, 17)

    urgent_hard_score, urgent_hard_level, _, _ = engine.score_task(
        deadline_str=(ref + timedelta(days=1)).isoformat(),
        difficulty="Hard",
        estimated_hours=3.0,
        task_type="Exam",
        available_hours=6.0,
        reference_date=ref,
    )
    distant_easy_score, distant_easy_level, _, _ = engine.score_task(
        deadline_str=(ref + timedelta(days=16)).isoformat(),
        difficulty="Easy",
        estimated_hours=1.0,
        task_type="Quiz",
        available_hours=6.0,
        reference_date=ref,
    )

    assert urgent_hard_score > distant_easy_score
    assert urgent_hard_level == "Critical"
    assert distant_easy_level == "Low"


def test_overdue_task_is_critical_and_labeled_overdue() -> None:
    engine = PriorityEngine()
    ref = date(2026, 12, 17)
    score, level, days_left, label = engine.score_task(
        deadline_str=(ref - timedelta(days=2)).isoformat(),
        difficulty="Medium",
        estimated_hours=2.0,
        task_type="Assignment",
        available_hours=5.0,
        reference_date=ref,
    )
    assert days_left == -2
    assert level == "Critical"
    assert score >= 75.0
    assert "Overdue (2d)" in label


def test_completed_task_gets_zero_score_and_sorts_after_pending() -> None:
    engine = PriorityEngine()
    ref = date(2026, 12, 17)
    df = pd.DataFrame(
        [
            {
                "task_id": "TSK-001",
                "task_name": "Finished Quiz",
                "subject": "Math",
                "task_type": "Quiz",
                "deadline": ref.isoformat(),
                "difficulty": "Hard",
                "estimated_hours": 2.0,
                "description": "",
                "status": "Completed",
            },
            {
                "task_id": "TSK-002",
                "task_name": "Pending Lab",
                "subject": "CS",
                "task_type": "Assignment",
                "deadline": (ref + timedelta(days=5)).isoformat(),
                "difficulty": "Medium",
                "estimated_hours": 1.5,
                "description": "",
                "status": "Pending",
            },
        ]
    )
    evaluated = engine.evaluate_tasks(df, available_hours=6.0, reference_date=ref)
    assert evaluated.iloc[0]["task_id"] == "TSK-002"
    assert evaluated.iloc[1]["task_id"] == "TSK-001"
    assert evaluated.iloc[1]["priority_score"] == 0.0


def test_upcoming_deadlines_filters_within_window() -> None:
    engine = PriorityEngine()
    ref = date(2026, 12, 17)
    df = pd.DataFrame(
        [
            {
                "task_id": "TSK-001",
                "task_name": "Near Task",
                "subject": "AI",
                "task_type": "Quiz",
                "deadline": (ref + timedelta(days=2)).isoformat(),
                "difficulty": "Medium",
                "estimated_hours": 1.0,
                "description": "",
                "status": "Pending",
            },
            {
                "task_id": "TSK-002",
                "task_name": "Far Task",
                "subject": "Web",
                "task_type": "Project",
                "deadline": (ref + timedelta(days=20)).isoformat(),
                "difficulty": "Easy",
                "estimated_hours": 3.0,
                "description": "",
                "status": "Pending",
            },
        ]
    )
    evaluated = engine.evaluate_tasks(df, available_hours=6.0, reference_date=ref)
    upcoming = engine.get_upcoming_deadlines(evaluated, within_days=7)
    assert len(upcoming) == 1
    assert upcoming.iloc[0]["task_id"] == "TSK-001"
