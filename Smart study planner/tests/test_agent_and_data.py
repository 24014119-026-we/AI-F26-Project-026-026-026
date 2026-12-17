"""End-to-end tests for SmartStudyPlannerAgent, CSV persistence across restarts, and reports."""

from datetime import date
from pathlib import Path

import pandas as pd

from src.agent import SmartStudyPlannerAgent


def test_agent_cycle_persistence_and_report_exports(tmp_path: Path) -> None:
    # First session: load sample data, add one custom task, run agent cycle
    agent_session_1 = SmartStudyPlannerAgent(base_dir=tmp_path)
    agent_session_1.data_manager.load_sample_tasks(save_as_active=True, refresh_dates=True)
    agent_session_1.task_manager.add_task(
        {
            "task_name": "Compiler Design Lexical Analyzer",
            "subject": "Compiler Construction",
            "task_type": "Project",
            "deadline": date.today().isoformat(),
            "difficulty": "Hard",
            "estimated_hours": 2.0,
            "description": "Tokenize arithmetic expressions",
            "status": "Pending",
        }
    )

    bundle1 = agent_session_1.run_cycle(plan_date=date.today(), available_hours=5.0, save_outputs=True)
    assert bundle1.summary_metrics["total_tasks"] == 11
    assert "summary" in bundle1.exported_files
    assert bundle1.exported_files["summary"].exists()
    assert bundle1.exported_files["prioritized_tasks"].exists()
    assert bundle1.exported_files["subject_workload"].exists()
    assert bundle1.exported_files["schedule"].exists()

    # Simulated application restart: fresh SmartStudyPlannerAgent instance reading same directory
    agent_session_2 = SmartStudyPlannerAgent(base_dir=tmp_path)
    reloaded_tasks = agent_session_2.task_manager.get_all_tasks()
    assert len(reloaded_tasks) == 11
    assert "Compiler Design Lexical Analyzer" in set(reloaded_tasks["task_name"])

    saved_schedule = agent_session_2.data_manager.load_latest_schedule()
    assert not saved_schedule.empty
    assert pd.to_numeric(saved_schedule[saved_schedule["entry_type"] == "Study"]["duration_hours"]).sum() <= 5.0
