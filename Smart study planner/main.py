"""Command-line entry point for Smart Study Planner Agent.

Supports interactive terminal execution as described in the project proposal,
or quick demo mode using `--demo` to run the full Perception -> Decision -> Action cycle.
"""

from __future__ import annotations

import argparse
from datetime import date
import sys

from src.agent import SmartStudyPlannerAgent
from src.task_manager import TaskValidationError


def print_banner() -> None:
    """Display CLI application header."""
    print("=" * 72)
    print("               SMART STUDY PLANNER AGENT (CLI MODE)")
    print("       Perception -> Decision -> Action | Local CSV Persistence")
    print("=" * 72)


def run_demo_cycle(hours: float, plan_date: date, load_sample: bool = False) -> int:
    """Execute the full agent cycle and print formatted tables to terminal."""
    agent = SmartStudyPlannerAgent()
    if load_sample or agent.task_manager.get_all_tasks().empty:
        agent.data_manager.load_sample_tasks(save_as_active=True, refresh_dates=True)
        print("[INFO] Loaded realistic university sample dataset into data/tasks.csv.\n")

    bundle = agent.run_cycle(
        plan_date=plan_date,
        available_hours=hours,
        save_outputs=True,
    )

    profile = bundle.student_profile
    metrics = bundle.summary_metrics

    print(
        f"Student: {profile['student_name']} ({profile['roll_number']}) | "
        f"Program: {profile['program']} | Plan Date: {bundle.schedule_result.plan_date}"
    )
    print(
        f"Daily Available Study Hours: {bundle.schedule_result.available_hours:.1f} hrs | "
        f"Scheduled: {bundle.schedule_result.scheduled_study_hours:.1f} hrs | "
        f"Utilization: {bundle.schedule_result.utilization_pct:.1f}%"
    )
    print("-" * 72)
    print(
        f"Summary -> Total: {metrics['total_tasks']} | Completed: {metrics['completed_tasks']} | "
        f"Pending: {metrics['pending_tasks']} | Urgent: {metrics['urgent_tasks']} | "
        f"Completion Rate: {metrics['completion_rate_pct']}%"
    )

    print("\n[1] PRIORITIZED PENDING TASKS")
    pending_eval = bundle.evaluated_tasks_df[bundle.evaluated_tasks_df["status"] == "Pending"]
    if pending_eval.empty:
        print("  No pending tasks.")
    else:
        cols = [
            "task_id",
            "task_name",
            "subject",
            "deadline",
            "difficulty",
            "estimated_hours",
            "priority_score",
            "priority_level",
            "deadline_status",
        ]
        print(pending_eval[cols].to_string(index=False))

    print("\n[2] GENERATED DAILY STUDY TIMETABLE")
    print(f"  Status: {bundle.schedule_result.message}")
    if not bundle.schedule_result.schedule_df.empty:
        sched_cols = [
            "start_time",
            "end_time",
            "entry_type",
            "task_id",
            "task_name",
            "priority_level",
            "duration_hours",
        ]
        print(bundle.schedule_result.schedule_df[sched_cols].to_string(index=False))

    if not bundle.schedule_result.deferred_tasks_df.empty:
        print("\n[3] REMAINING PENDING TASKS (DEFERRED DUE TO DAILY HOUR LIMIT)")
        def_cols = ["task_id", "task_name", "subject", "deadline", "estimated_hours", "priority_level"]
        print(bundle.schedule_result.deferred_tasks_df[def_cols].to_string(index=False))

    print("\n[4] EXPORTED CSV FILES")
    for label, path in bundle.exported_files.items():
        print(f"  - {label}: {path}")
    print("=" * 72)
    return 0


def run_interactive_cli() -> int:
    """Interactive terminal workflow for entering profile, adding tasks, and generating a plan."""
    print_banner()
    agent = SmartStudyPlannerAgent()
    profile = agent.data_manager.load_student_profile()

    print(f"\nCurrent Student: {profile['student_name']} ({profile['roll_number']})")
    use_sample = input("Load university sample tasks? (y/n) [y]: ").strip().lower() or "y"
    if use_sample == "y":
        agent.data_manager.load_sample_tasks(save_as_active=True, refresh_dates=True)
        print("Sample tasks loaded.\n")

    while True:
        add_more = input("Would you like to add a new academic task? (y/n) [n]: ").strip().lower() or "n"
        if add_more != "y":
            break
        try:
            task_name = input("  Task name: ").strip()
            subject = input("  Subject: ").strip()
            task_type = input("  Type (Assignment/Quiz/Exam/Project) [Assignment]: ").strip() or "Assignment"
            deadline = input("  Deadline (YYYY-MM-DD): ").strip()
            difficulty = input("  Difficulty (Easy/Medium/Hard) [Medium]: ").strip() or "Medium"
            est_hours = float(input("  Estimated hours (e.g., 2.0): ").strip())
            desc = input("  Description (optional): ").strip()
            created = agent.task_manager.add_task(
                {
                    "task_name": task_name,
                    "subject": subject,
                    "task_type": task_type,
                    "deadline": deadline,
                    "difficulty": difficulty,
                    "estimated_hours": est_hours,
                    "description": desc,
                    "status": "Pending",
                }
            )
            print(f"  Added task {created['task_id']}: {created['task_name']}\n")
        except (TaskValidationError, ValueError) as exc:
            print(f"  [Validation Error] {exc}\n")

    hours_raw = input(
        f"Available study hours for today [{profile['daily_study_hours']}]: "
    ).strip()
    try:
        hours = float(hours_raw) if hours_raw else float(profile["daily_study_hours"])
    except ValueError:
        print("Invalid number entered; using default study hours.")
        hours = float(profile["daily_study_hours"])

    profile["daily_study_hours"] = hours
    agent.data_manager.save_student_profile(profile)
    print()
    return run_demo_cycle(hours=hours, plan_date=date.today(), load_sample=False)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI flags."""
    parser = argparse.ArgumentParser(description="Smart Study Planner Agent CLI")
    parser.add_argument("--demo", action="store_true", help="Run non-interactive demonstration mode")
    parser.add_argument("--sample", action="store_true", help="Reload sample university tasks before running")
    parser.add_argument("--hours", type=float, default=6.0, help="Available daily study hours (default: 6.0)")
    parser.add_argument("--date", type=str, default=date.today().isoformat(), help="Plan date YYYY-MM-DD")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args(sys.argv[1:])
    if args.demo:
        target_date = date.fromisoformat(args.date)
        raise SystemExit(run_demo_cycle(hours=args.hours, plan_date=target_date, load_sample=args.sample))
    raise SystemExit(run_interactive_cli())
