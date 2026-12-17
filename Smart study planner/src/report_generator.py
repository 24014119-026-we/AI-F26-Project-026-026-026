"""Analytics and CSV report generation for Smart Study Planner Agent."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.data_manager import DataManager
from src.scheduler import ScheduleResult


class ReportGenerator:
    """Computes study progress analytics and exports summary/detail reports to CSV."""

    def __init__(self, data_manager: Optional[DataManager] = None) -> None:
        self.data_manager = data_manager or DataManager()

    @staticmethod
    def compute_summary_metrics(evaluated_df: pd.DataFrame) -> Dict[str, Any]:
        """Compute high-level KPIs across all academic tasks."""
        if evaluated_df.empty:
            return {
                "total_tasks": 0,
                "completed_tasks": 0,
                "pending_tasks": 0,
                "urgent_tasks": 0,
                "critical_tasks": 0,
                "overdue_tasks": 0,
                "completion_rate_pct": 0.0,
                "total_pending_hours": 0.0,
                "total_completed_hours": 0.0,
            }

        completed_df = evaluated_df[evaluated_df["status"] == "Completed"]
        pending_df = evaluated_df[evaluated_df["status"] == "Pending"]

        urgent_count = int(evaluated_df["is_urgent"].sum()) if "is_urgent" in evaluated_df.columns else 0
        critical_count = (
            int(((evaluated_df["status"] == "Pending") & (evaluated_df["priority_level"] == "Critical")).sum())
            if "priority_level" in evaluated_df.columns
            else 0
        )
        overdue_count = (
            int(((evaluated_df["status"] == "Pending") & (evaluated_df["days_remaining"] < 0)).sum())
            if "days_remaining" in evaluated_df.columns
            else 0
        )

        total_tasks = len(evaluated_df)
        completed_tasks = len(completed_df)
        completion_rate = round((completed_tasks / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": len(pending_df),
            "urgent_tasks": urgent_count,
            "critical_tasks": critical_count,
            "overdue_tasks": overdue_count,
            "completion_rate_pct": completion_rate,
            "total_pending_hours": round(float(pending_df["estimated_hours"].sum()), 2),
            "total_completed_hours": round(float(completed_df["estimated_hours"].sum()), 2),
        }

    @staticmethod
    def subject_workload_breakdown(evaluated_df: pd.DataFrame) -> pd.DataFrame:
        """Aggregate task counts and estimated hours by subject."""
        if evaluated_df.empty:
            return pd.DataFrame(
                columns=["subject", "total_tasks", "pending_tasks", "completed_tasks", "pending_hours", "total_hours"]
            )

        grouped = (
            evaluated_df.groupby("subject", as_index=False)
            .agg(
                total_tasks=("task_id", "count"),
                pending_tasks=("status", lambda s: int((s == "Pending").sum())),
                completed_tasks=("status", lambda s: int((s == "Completed").sum())),
                total_hours=("estimated_hours", "sum"),
            )
        )
        pending_hours_map = (
            evaluated_df[evaluated_df["status"] == "Pending"]
            .groupby("subject")["estimated_hours"]
            .sum()
            .to_dict()
        )
        grouped["pending_hours"] = grouped["subject"].map(lambda s: round(float(pending_hours_map.get(s, 0.0)), 2))
        grouped["total_hours"] = grouped["total_hours"].round(2)
        return grouped.sort_values(by=["pending_hours", "total_hours"], ascending=[False, False]).reset_index(drop=True)

    @staticmethod
    def priority_distribution(evaluated_df: pd.DataFrame) -> pd.DataFrame:
        """Return counts of pending tasks across Critical, High, Medium, Low priority tiers."""
        tiers = ["Critical", "High", "Medium", "Low"]
        pending = evaluated_df[evaluated_df["status"] == "Pending"] if not evaluated_df.empty else evaluated_df
        rows = []
        for tier in tiers:
            if pending.empty or "priority_level" not in pending.columns:
                count = 0
                hours = 0.0
            else:
                subset = pending[pending["priority_level"] == tier]
                count = len(subset)
                hours = round(float(subset["estimated_hours"].sum()), 2)
            rows.append({"priority_level": tier, "task_count": count, "estimated_hours": hours})
        return pd.DataFrame(rows)

    def export_reports(
        self,
        evaluated_df: pd.DataFrame,
        schedule_result: Optional[ScheduleResult] = None,
        student_profile: Optional[Dict[str, Any]] = None,
        export_tag: Optional[str] = None,
    ) -> Dict[str, Path]:
        """Export prioritized tasks, completion summary, subject workload, and schedule to CSV."""
        self.data_manager.ensure_directories()
        tag = export_tag or datetime.now().strftime("%Y%m%d_%H%M%S")
        reports_dir = self.data_manager.reports_dir

        # 1. Prioritized full task report
        prioritized_path = reports_dir / "prioritized_tasks_report.csv"
        evaluated_df.to_csv(prioritized_path, index=False)

        # 2. Completed vs Pending summary report
        metrics = self.compute_summary_metrics(evaluated_df)
        summary_rows = [
            {"metric": "Report Generated Date", "value": date.today().isoformat()},
            {"metric": "Student Name", "value": (student_profile or {}).get("student_name", "N/A")},
            {"metric": "Total Academic Tasks", "value": metrics["total_tasks"]},
            {"metric": "Completed Tasks", "value": metrics["completed_tasks"]},
            {"metric": "Pending Tasks", "value": metrics["pending_tasks"]},
            {"metric": "Urgent Tasks", "value": metrics["urgent_tasks"]},
            {"metric": "Critical Tasks", "value": metrics["critical_tasks"]},
            {"metric": "Completion Rate (%)", "value": metrics["completion_rate_pct"]},
            {"metric": "Total Pending Hours", "value": metrics["total_pending_hours"]},
            {"metric": "Total Completed Hours", "value": metrics["total_completed_hours"]},
        ]
        if schedule_result is not None:
            summary_rows.extend(
                [
                    {"metric": "Plan Date", "value": schedule_result.plan_date},
                    {"metric": "Available Study Hours", "value": schedule_result.available_hours},
                    {"metric": "Scheduled Study Hours", "value": schedule_result.scheduled_study_hours},
                    {"metric": "Deferred Pending Tasks", "value": len(schedule_result.deferred_tasks_df)},
                ]
            )
        summary_path = reports_dir / "study_summary_report.csv"
        pd.DataFrame(summary_rows).to_csv(summary_path, index=False)

        # 3. Subject workload report
        workload_path = reports_dir / "subject_workload_report.csv"
        self.subject_workload_breakdown(evaluated_df).to_csv(workload_path, index=False)

        # 4. Timestamped archive snapshot
        snapshot_path = reports_dir / f"study_report_{tag}.csv"
        evaluated_df.to_csv(snapshot_path, index=False)

        paths: Dict[str, Path] = {
            "prioritized_tasks": prioritized_path,
            "summary": summary_path,
            "subject_workload": workload_path,
            "snapshot": snapshot_path,
        }
        if schedule_result is not None and not schedule_result.schedule_df.empty:
            sched_path = self.data_manager.save_schedule(schedule_result.schedule_df, schedule_result.plan_date)
            paths["schedule"] = sched_path

        return paths
