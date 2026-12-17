"""Automated tests for TaskManager CRUD, validation, completion, and filtering."""

from pathlib import Path

import pytest

from src.data_manager import DataManager
from src.priority_engine import PriorityEngine
from src.task_manager import TaskManager, TaskValidationError


def test_add_edit_complete_and_delete_task(tmp_path: Path) -> None:
    dm = DataManager(base_dir=tmp_path)
    tm = TaskManager(data_manager=dm)

    created = tm.add_task(
        {
            "task_name": "Operating Systems Lab 4",
            "subject": "Operating Systems",
            "task_type": "Assignment",
            "deadline": "2026-12-22",
            "difficulty": "Hard",
            "estimated_hours": 3.0,
            "description": "Semaphore synchronization in C",
            "status": "Pending",
        }
    )
    assert created["task_id"] == "TSK-001"
    assert len(tm.get_all_tasks()) == 1

    updated = tm.update_task("TSK-001", {"estimated_hours": 4.5, "difficulty": "Medium"})
    assert float(updated["estimated_hours"]) == 4.5
    assert updated["difficulty"] == "Medium"

    completed = tm.mark_task_status("TSK-001", "Completed")
    assert completed["status"] == "Completed"
    assert completed["completed_at"] != ""

    deleted = tm.delete_task("TSK-001")
    assert deleted is True
    assert tm.get_all_tasks().empty


def test_task_validation_rejects_invalid_inputs(tmp_path: Path) -> None:
    tm = TaskManager(data_manager=DataManager(base_dir=tmp_path))

    with pytest.raises(TaskValidationError):
        tm.add_task(
            {
                "task_name": "",
                "subject": "Math",
                "task_type": "Quiz",
                "deadline": "2026-12-22",
                "difficulty": "Easy",
                "estimated_hours": 1.0,
            }
        )

    with pytest.raises(TaskValidationError):
        tm.add_task(
            {
                "task_name": "Valid Name",
                "subject": "Math",
                "task_type": "Quiz",
                "deadline": "22-12-2026",
                "difficulty": "Easy",
                "estimated_hours": 1.0,
            }
        )

    with pytest.raises(TaskValidationError):
        tm.add_task(
            {
                "task_name": "Valid Name",
                "subject": "Math",
                "task_type": "Quiz",
                "deadline": "2026-12-22",
                "difficulty": "Easy",
                "estimated_hours": -2.0,
            }
        )


def test_filter_tasks_by_subject_priority_and_status(tmp_path: Path) -> None:
    dm = DataManager(base_dir=tmp_path)
    tm = TaskManager(data_manager=dm)
    df = dm.load_sample_tasks(save_as_active=True, refresh_dates=True)
    evaluated = PriorityEngine().evaluate_tasks(df, available_hours=6.0)

    math_only = tm.filter_tasks(evaluated, subject="Mathematics")
    assert not math_only.empty
    assert set(math_only["subject"]) == {"Mathematics"}

    completed_only = tm.filter_tasks(evaluated, status="Completed")
    assert len(completed_only) == 2
    assert set(completed_only["status"]) == {"Completed"}
