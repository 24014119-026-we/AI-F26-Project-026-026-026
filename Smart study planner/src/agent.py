"""Three-stage Intelligent Agent orchestrator (Perception -> Decision -> Action)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.data_manager import DataManager
from src.priority_engine import PriorityEngine
from src.report_generator import ReportGenerator
from src.scheduler import ScheduleResult, StudyScheduler
from src.task_manager import TaskManager


@dataclass
class AgentExecutionBundle:
    """Complete output of one Perception -> Decision -> Action cycle."""

    student_profile: Dict[str, Any]
    raw_tasks_df: pd.DataFrame
    evaluated_tasks_df: pd.DataFrame
    upcoming_deadlines_df: pd.DataFrame
    schedule_result: ScheduleResult
    summary_metrics: Dict[str, Any]
    priority_distribution_df: pd.DataFrame
    subject_workload_df: pd.DataFrame
    exported_files: Dict[str, Path]


class SmartStudyPlannerAgent:
    """Coordinates Perception, Decision, and Action stages for daily academic planning."""

    def __init__(self, base_dir: Optional[Path | str] = None) -> None:
        self.data_manager = DataManager(base_dir=base_dir)
        self.task_manager = TaskManager(data_manager=self.data_manager)
        self.priority_engine = PriorityEngine()
        self.scheduler = StudyScheduler()
        self.report_generator = ReportGenerator(data_manager=self.data_manager)

    def perceive(
        self,
        available_hours: Optional[float] = None,
        start_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Stage 1 (Perception): Read student profile, tasks, deadlines, and available hours."""
        profile = self.data_manager.load_student_profile()
        if available_hours is not None:
            profile["daily_study_hours"] = float(available_hours)
        if start_time is not None:
            profile["preferred_start_time"] = str(start_time)
        tasks_df = self.task_manager.get_all_tasks()
        return {"student_profile": profile, "tasks_df": tasks_df}

    def decide(
        self,
        tasks_df: pd.DataFrame,
        available_hours: float,
        plan_date: Optional[date] = None,
        start_time: str = "09:00",
        break_minutes: int = 15,
        reference_date: Optional[date] = None,
    ) -> Dict[str, Any]:
        """Stage 2 (Decision): Score priorities, sort tasks, detect urgent deadlines, and schedule."""
        ref = reference_date or plan_date or date.today()
        evaluated_df = self.priority_engine.evaluate_tasks(
            tasks_df=tasks_df,
            available_hours=available_hours,
            reference_date=ref,
        )
        upcoming_df = self.priority_engine.get_upcoming_deadlines(evaluated_df, within_days=7)
        schedule_result = self.scheduler.generate_daily_schedule(
            evaluated_tasks_df=evaluated_df,
            plan_date=plan_date or ref,
            available_hours=available_hours,
            start_time=start_time,
            break_minutes=break_minutes,
        )
        return {
            "evaluated_tasks_df": evaluated_df,
            "upcoming_deadlines_df": upcoming_df,
            "schedule_result": schedule_result,
        }

    def act(
        self,
        student_profile: Dict[str, Any],
        evaluated_tasks_df: pd.DataFrame,
        schedule_result: ScheduleResult,
        save_outputs: bool = True,
    ) -> Dict[str, Any]:
        """Stage 3 (Action): Compute analytics reports and persist CSV outputs."""
        metrics = self.report_generator.compute_summary_metrics(evaluated_tasks_df)
        priority_dist = self.report_generator.priority_distribution(evaluated_tasks_df)
        workload = self.report_generator.subject_workload_breakdown(evaluated_tasks_df)

        exported_files: Dict[str, Path] = {}
        if save_outputs:
            exported_files = self.report_generator.export_reports(
                evaluated_df=evaluated_tasks_df,
                schedule_result=schedule_result,
                student_profile=student_profile,
            )

        return {
            "summary_metrics": metrics,
            "priority_distribution_df": priority_dist,
            "subject_workload_df": workload,
            "exported_files": exported_files,
        }

    def run_cycle(
        self,
        plan_date: Optional[date] = None,
        available_hours: Optional[float] = None,
        start_time: Optional[str] = None,
        break_minutes: int = 15,
        save_outputs: bool = True,
        reference_date: Optional[date] = None,
    ) -> AgentExecutionBundle:
        """Execute full Perception -> Decision -> Action workflow end to end."""
        perceived = self.perceive(available_hours=available_hours, start_time=start_time)
        profile = perceived["student_profile"]
        raw_df = perceived["tasks_df"]

        eff_hours = float(profile["daily_study_hours"])
        eff_start = str(profile.get("preferred_start_time", "09:00"))

        decided = self.decide(
            tasks_df=raw_df,
            available_hours=eff_hours,
            plan_date=plan_date,
            start_time=eff_start,
            break_minutes=break_minutes,
            reference_date=reference_date,
        )
        acted = self.act(
            student_profile=profile,
            evaluated_tasks_df=decided["evaluated_tasks_df"],
            schedule_result=decided["schedule_result"],
            save_outputs=save_outputs,
        )

        return AgentExecutionBundle(
            student_profile=profile,
            raw_tasks_df=raw_df,
            evaluated_tasks_df=decided["evaluated_tasks_df"],
            upcoming_deadlines_df=decided["upcoming_deadlines_df"],
            schedule_result=decided["schedule_result"],
            summary_metrics=acted["summary_metrics"],
            priority_distribution_df=acted["priority_distribution_df"],
            subject_workload_df=acted["subject_workload_df"],
            exported_files=acted["exported_files"],
        )
