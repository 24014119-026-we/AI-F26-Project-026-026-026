"""Streamlit GUI application for the Smart Study Planner Agent."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.agent import SmartStudyPlannerAgent
from src.task_manager import (
    TaskValidationError,
    VALID_DIFFICULTIES,
    VALID_STATUSES,
    VALID_TASK_TYPES,
)

st.set_page_config(
    page_title="Smart Study Planner Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #2563eb 100%);
        color: #ffffff;
        padding: 1.4rem 1.8rem;
        border-radius: 14px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.14);
    }
    .hero-banner h1 {
        margin: 0 0 0.35rem 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: #ffffff;
    }
    .hero-banner p {
        margin: 0;
        color: #dbeafe;
        font-size: 0.96rem;
    }
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .kpi-card.urgent { border-left-color: #dc2626; }
    .kpi-card.success { border-left-color: #16a34a; }
    .kpi-card.warning { border-left-color: #d97706; }
    .kpi-label {
        font-size: 0.80rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        font-weight: 600;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0.15rem 0;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #475569;
    }
    .stage-pill {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
        margin-right: 0.4rem;
    }
    .formula-box {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        font-size: 0.92rem;
    }
</style>
"""

PRIORITY_COLORS = {
    "Critical": "#dc2626",
    "High": "#ea580c",
    "Medium": "#d97706",
    "Low": "#16a34a",
}


def get_agent() -> SmartStudyPlannerAgent:
    """Instantiate agent bound to workspace root."""
    return SmartStudyPlannerAgent(base_dir=Path(__file__).resolve().parent)


def render_kpi_card(label: str, value: str, sub: str, variant: str = "") -> None:
    """Render styled HTML KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card {variant}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ensure_initial_data(agent: SmartStudyPlannerAgent) -> None:
    """Ensure sample_tasks.csv exists and initialize tasks on first run if empty."""
    agent.data_manager.ensure_sample_file()
    if not agent.data_manager.tasks_file.exists():
        agent.data_manager.load_sample_tasks(save_as_active=True, refresh_dates=True)


def render_sidebar(agent: SmartStudyPlannerAgent) -> tuple[str, float, date, str, int]:
    """Render navigation, student profile controls, and sample data loader."""
    profile = agent.data_manager.load_student_profile()

    st.sidebar.markdown("## 🎓 Smart Study Planner")
    st.sidebar.caption("Intelligent Academic Task & Schedule Agent")

    pages = [
        "📊 Dashboard",
        "➕ Add Academic Task",
        "📋 Task Management",
        "🎯 Priority & Deadlines",
        "📅 Daily Study Planner",
        "📈 Reports & Analytics",
    ]

    # Support optional query param ?page=... for deterministic navigation/testing
    query_page = st.query_params.get("page", "")
    default_index = 0
    page_aliases = {
        "dashboard": 0,
        "add": 1,
        "tasks": 2,
        "priority": 3,
        "planner": 4,
        "reports": 5,
    }
    if query_page in page_aliases:
        default_index = page_aliases[query_page]

    selected_page = st.sidebar.radio("Navigation", pages, index=default_index)

    st.sidebar.divider()
    st.sidebar.markdown("### 👤 Student Profile")
    with st.sidebar.form("profile_form"):
        student_name = st.text_input("Student Name", value=profile["student_name"])
        roll_number = st.text_input("Roll Number", value=profile["roll_number"])
        daily_hours = st.number_input(
            "Daily Available Study Hours",
            min_value=0.5,
            max_value=16.0,
            value=float(profile["daily_study_hours"]),
            step=0.5,
        )
        start_time = st.text_input("Preferred Start Time (HH:MM)", value=profile["preferred_start_time"])
        if st.form_submit_button("Save Profile", use_container_width=True):
            agent.data_manager.save_student_profile(
                {
                    **profile,
                    "student_name": student_name,
                    "roll_number": roll_number,
                    "daily_study_hours": daily_hours,
                    "preferred_start_time": start_time,
                }
            )
            st.sidebar.success("Student profile saved to CSV.")
            st.rerun()

    st.sidebar.divider()
    st.sidebar.markdown("### ⚡ Quick Actions")
    if st.sidebar.button("📥 Load Sample University Data", use_container_width=True):
        agent.data_manager.load_sample_tasks(save_as_active=True, refresh_dates=True)
        st.sidebar.success("Sample university tasks loaded!")
        st.rerun()

    plan_date = date.today()
    break_minutes = 15
    return selected_page, float(profile["daily_study_hours"]), plan_date, profile["preferred_start_time"], break_minutes


def page_dashboard(bundle) -> None:
    """Render Main Dashboard (KPI cards, charts, upcoming deadlines, agent stage summary)."""
    profile = bundle.student_profile
    metrics = bundle.summary_metrics
    sched = bundle.schedule_result

    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>Welcome back, {profile['student_name']}!</h1>
            <p>Roll No: <b>{profile['roll_number']}</b> &nbsp;|&nbsp; {profile['program']} ({profile['semester']})
            &nbsp;|&nbsp; Daily Study Capacity: <b>{sched.available_hours:.1f} hrs/day</b></p>
            <div style="margin-top: 0.7rem;">
                <span class="stage-pill">1. Perception: {metrics['total_tasks']} Tasks Loaded</span>
                <span class="stage-pill">2. Decision: {metrics['critical_tasks']} Critical / {metrics['urgent_tasks']} Urgent</span>
                <span class="stage-pill">3. Action: {len(sched.scheduled_tasks_df)} Scheduled Today</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Total Tasks", str(metrics["total_tasks"]), "All academic items")
    with c2:
        render_kpi_card(
            "Completed",
            str(metrics["completed_tasks"]),
            f"{metrics['completion_rate_pct']}% completion rate",
            "success",
        )
    with c3:
        render_kpi_card(
            "Pending Tasks",
            str(metrics["pending_tasks"]),
            f"{metrics['total_pending_hours']:.1f} est. hours left",
            "warning",
        )
    with c4:
        render_kpi_card(
            "Urgent Tasks",
            str(metrics["urgent_tasks"]),
            f"{metrics['critical_tasks']} Critical priority",
            "urgent",
        )
    with c5:
        render_kpi_card(
            "Study Hours Today",
            f"{sched.scheduled_study_hours:.1f} / {sched.available_hours:.1f}h",
            f"{sched.utilization_pct:.0f}% capacity utilized",
        )

    st.markdown("")
    col_left, col_right = st.columns([1.15, 1])

    with col_left:
        st.subheader("📊 Task Completion & Priority Overview")
        tab_a, tab_b = st.tabs(["Progress Status", "Priority Distribution"])
        with tab_a:
            status_df = pd.DataFrame(
                [
                    {"Status": "Completed", "Count": metrics["completed_tasks"]},
                    {"Status": "Pending", "Count": metrics["pending_tasks"]},
                ]
            )
            fig_status = px.pie(
                status_df,
                names="Status",
                values="Count",
                hole=0.55,
                color="Status",
                color_discrete_map={"Completed": "#16a34a", "Pending": "#f59e0b"},
            )
            fig_status.update_layout(margin=dict(t=20, b=20, l=10, r=10), height=290)
            st.plotly_chart(fig_status, use_container_width=True)

        with tab_b:
            pdist = bundle.priority_distribution_df
            fig_prio = px.bar(
                pdist,
                x="priority_level",
                y="task_count",
                color="priority_level",
                color_discrete_map=PRIORITY_COLORS,
                text="task_count",
                labels={"priority_level": "Priority Level", "task_count": "Pending Tasks"},
            )
            fig_prio.update_layout(showlegend=False, margin=dict(t=20, b=20, l=10, r=10), height=290)
            st.plotly_chart(fig_prio, use_container_width=True)

    with col_right:
        st.subheader("⏰ Upcoming Deadlines (Next 7 Days)")
        upcoming = bundle.upcoming_deadlines_df
        if upcoming.empty:
            st.info("No urgent deadlines in the next 7 days.")
        else:
            disp = upcoming[
                ["task_id", "task_name", "subject", "deadline", "priority_level", "deadline_status"]
            ].head(6)
            st.dataframe(disp, use_container_width=True, hide_index=True, height=300)

    st.subheader("🗓️ Today's Recommended Study Focus")
    if sched.schedule_df.empty:
        st.warning(sched.message)
    else:
        st.success(sched.message)
        study_only = sched.schedule_df[
            ["start_time", "end_time", "entry_type", "task_name", "subject", "priority_level", "duration_hours"]
        ]
        st.dataframe(study_only, use_container_width=True, hide_index=True)


def page_add_task(agent: SmartStudyPlannerAgent) -> None:
    """Render Add Academic Task page."""
    st.title("➕ Add Academic Task")
    st.caption("Stage 1 (Perception): Capture assignments, quizzes, exams, and projects for intelligent scheduling.")

    with st.form("add_task_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            task_name = st.text_input("Task Name *", placeholder="e.g., Machine Learning Lab Report 3")
            subject = st.text_input("Subject *", placeholder="e.g., Artificial Intelligence")
            task_type = st.selectbox("Task Type *", VALID_TASK_TYPES)
            deadline = st.date_input("Submission Deadline *", value=date.today() + timedelta(days=3))
        with c2:
            difficulty = st.selectbox("Difficulty Level *", VALID_DIFFICULTIES, index=1)
            estimated_hours = st.number_input(
                "Estimated Completion Time (Hours) *",
                min_value=0.5,
                max_value=40.0,
                value=2.0,
                step=0.5,
            )
            status = st.selectbox("Completion Status", VALID_STATUSES, index=0)
            description = st.text_area(
                "Task Description",
                placeholder="Topics to cover, submission format, or grading notes...",
                height=104,
            )

        submitted = st.form_submit_button("✅ Add Task to Study Planner", type="primary", use_container_width=True)
        if submitted:
            try:
                created = agent.task_manager.add_task(
                    {
                        "task_name": task_name,
                        "subject": subject,
                        "task_type": task_type,
                        "deadline": deadline.isoformat(),
                        "difficulty": difficulty,
                        "estimated_hours": estimated_hours,
                        "description": description,
                        "status": status,
                    }
                )
                st.success(
                    f"Added task **{created['task_id']} — {created['task_name']}** "
                    f"(Deadline: {created['deadline']}, Difficulty: {created['difficulty']})."
                )
            except TaskValidationError as exc:
                st.error(f"Validation Error: {exc}")

    st.divider()
    st.subheader("📚 Current Tasks Snapshot")
    current = agent.task_manager.get_all_tasks()
    if current.empty:
        st.info("No tasks recorded yet. Add a task above or click 'Load Sample University Data' in the sidebar.")
    else:
        st.dataframe(
            current[["task_id", "task_name", "subject", "task_type", "deadline", "difficulty", "estimated_hours", "status"]],
            use_container_width=True,
            hide_index=True,
        )


def page_task_management(agent: SmartStudyPlannerAgent, bundle) -> None:
    """Render Task Management page (Filter, Edit, Complete, Delete, Completed vs Pending)."""
    st.title("📋 Academic Task Management")
    evaluated = bundle.evaluated_tasks_df

    query_tab = st.query_params.get("tab", "")
    tab_list, tab_status = st.tabs(["📑 All Tasks & Actions", "✅ Completed vs Pending Tasks"])

    if query_tab == "completed_pending":
        st.info("Showing **Completed vs Pending Tasks** view below (also accessible in the second tab).")

    with tab_list:
        if evaluated.empty:
            st.info("No tasks available. Add tasks or load sample data from the sidebar.")
        else:
            f1, f2, f3, f4 = st.columns(4)
            subjects = ["All"] + sorted(evaluated["subject"].unique().tolist())
            with f1:
                sel_subject = st.selectbox("Filter by Subject", subjects)
            with f2:
                sel_priority = st.selectbox("Filter by Priority", ["All", "Critical", "High", "Medium", "Low"])
            with f3:
                sel_status = st.selectbox("Filter by Status", ["All", "Pending", "Completed"])
            with f4:
                search_q = st.text_input("Search Keyword", placeholder="Title or subject...")

            filtered = agent.task_manager.filter_tasks(
                df=evaluated,
                subject=sel_subject,
                priority_level=sel_priority,
                status=sel_status,
                search_query=search_q,
            )

            st.markdown(f"**Showing {len(filtered)} of {len(evaluated)} task(s)**")
            display_cols = [
                "task_id",
                "task_name",
                "subject",
                "task_type",
                "deadline",
                "difficulty",
                "estimated_hours",
                "priority_score",
                "priority_level",
                "deadline_status",
                "status",
            ]
            st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

            st.divider()
            col_act, col_edit = st.columns([1, 1.3])
            task_options = {
                f"{row['task_id']} — {row['task_name']} ({row['status']})": row["task_id"]
                for _, row in evaluated.iterrows()
            }

            with col_act:
                st.subheader("⚡ Quick Task Actions")
                selected_label = st.selectbox("Select Task", list(task_options.keys()), key="quick_task_sel")
                selected_id = task_options[selected_label]
                selected_row = evaluated[evaluated["task_id"] == selected_id].iloc[0]

                b1, b2 = st.columns(2)
                with b1:
                    if selected_row["status"] == "Pending":
                        if st.button("✅ Mark Completed", use_container_width=True, type="primary"):
                            agent.task_manager.mark_task_status(selected_id, "Completed")
                            st.success(f"Marked {selected_id} as Completed!")
                            st.rerun()
                    else:
                        if st.button("↩️ Reopen Pending", use_container_width=True):
                            agent.task_manager.mark_task_status(selected_id, "Pending")
                            st.info(f"Reopened {selected_id} as Pending.")
                            st.rerun()
                with b2:
                    if st.button("🗑️ Delete Task", use_container_width=True):
                        agent.task_manager.delete_task(selected_id)
                        st.warning(f"Deleted task {selected_id}.")
                        st.rerun()

                st.caption(f"**Description:** {selected_row['description'] or 'No description provided.'}")

            with col_edit:
                st.subheader("✏️ Edit Selected Task")
                with st.form("edit_task_form"):
                    e_name = st.text_input("Task Name", value=str(selected_row["task_name"]))
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        e_subject = st.text_input("Subject", value=str(selected_row["subject"]))
                        e_type = st.selectbox(
                            "Task Type",
                            VALID_TASK_TYPES,
                            index=VALID_TASK_TYPES.index(selected_row["task_type"]),
                        )
                        e_deadline = st.date_input(
                            "Deadline",
                            value=date.fromisoformat(str(selected_row["deadline"])),
                        )
                    with ec2:
                        e_diff = st.selectbox(
                            "Difficulty",
                            VALID_DIFFICULTIES,
                            index=VALID_DIFFICULTIES.index(selected_row["difficulty"]),
                        )
                        e_hours = st.number_input(
                            "Estimated Hours",
                            min_value=0.5,
                            max_value=40.0,
                            value=float(selected_row["estimated_hours"]),
                            step=0.5,
                        )
                        e_status = st.selectbox(
                            "Status",
                            VALID_STATUSES,
                            index=VALID_STATUSES.index(selected_row["status"]),
                        )
                    e_desc = st.text_area("Description", value=str(selected_row["description"]), height=75)
                    if st.form_submit_button("💾 Save Task Changes", use_container_width=True):
                        try:
                            agent.task_manager.update_task(
                                selected_id,
                                {
                                    "task_name": e_name,
                                    "subject": e_subject,
                                    "task_type": e_type,
                                    "deadline": e_deadline.isoformat(),
                                    "difficulty": e_diff,
                                    "estimated_hours": e_hours,
                                    "status": e_status,
                                    "description": e_desc,
                                },
                            )
                            st.success(f"Updated {selected_id} successfully.")
                            st.rerun()
                        except TaskValidationError as exc:
                            st.error(f"Validation Error: {exc}")

    with tab_status:
        _render_completed_vs_pending(evaluated)


def _render_completed_vs_pending(evaluated: pd.DataFrame) -> None:
    """Render side-by-side Completed vs Pending academic tasks."""
    st.subheader("✅ Completed vs ⏳ Pending Academic Tasks")
    if evaluated.empty:
        st.info("No tasks recorded.")
        return

    pending_df = evaluated[evaluated["status"] == "Pending"]
    completed_df = evaluated[evaluated["status"] == "Completed"]

    m1, m2, m3 = st.columns(3)
    m1.metric("Pending Tasks", len(pending_df), f"{pending_df['estimated_hours'].sum():.1f} hrs remaining")
    m2.metric("Completed Tasks", len(completed_df), f"{completed_df['estimated_hours'].sum():.1f} hrs finished")
    rate = round((len(completed_df) / len(evaluated)) * 100, 1) if len(evaluated) else 0.0
    m3.metric("Completion Progress", f"{rate}%")

    st.progress(min(1.0, rate / 100.0))

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"#### ⏳ Pending Tasks ({len(pending_df)})")
        if pending_df.empty:
            st.success("All tasks are completed!")
        else:
            st.dataframe(
                pending_df[["task_id", "task_name", "subject", "deadline", "priority_level", "estimated_hours"]],
                use_container_width=True,
                hide_index=True,
            )
    with c2:
        st.markdown(f"#### ✅ Completed Tasks ({len(completed_df)})")
        if completed_df.empty:
            st.info("No completed tasks yet.")
        else:
            st.dataframe(
                completed_df[["task_id", "task_name", "subject", "task_type", "estimated_hours", "completed_at"]],
                use_container_width=True,
                hide_index=True,
            )


def page_priority_and_deadlines(bundle) -> None:
    """Render Intelligent Priority Analysis and Upcoming Deadlines."""
    st.title("🎯 Intelligent Priority System & Deadlines")
    evaluated = bundle.evaluated_tasks_df
    pending = evaluated[evaluated["status"] == "Pending"] if not evaluated.empty else evaluated

    tab_prio, tab_deadlines = st.tabs(["🧠 Priority Analysis", "⏰ Upcoming Deadlines"])

    with tab_prio:
        st.markdown(
            """
            <div class="formula-box">
            <b>Priority Scoring Formula (0 – 100 Points):</b>
            <code>Priority = Deadline Urgency (0–50) + Difficulty (8–25) + Effort & Capacity Pressure (0–15) + Task Type Impact (5–10)</code><br>
            <small><b>Tiers:</b> Critical (≥ 75 or overdue/24h Hard) &bull; High (55–74.9) &bull; Medium (35–54.9) &bull; Low (&lt; 35)</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("")
        if pending.empty:
            st.info("No pending tasks to prioritize.")
        else:
            fig = px.bar(
                pending.sort_values("priority_score", ascending=True),
                x="priority_score",
                y="task_name",
                orientation="h",
                color="priority_level",
                color_discrete_map=PRIORITY_COLORS,
                text="priority_score",
                hover_data=["subject", "deadline", "difficulty", "estimated_hours", "deadline_status"],
                labels={"priority_score": "Priority Score (0-100)", "task_name": "Academic Task"},
                title="Ranked Pending Tasks by Intelligent Priority Score",
            )
            fig.update_layout(height=380, margin=dict(t=45, b=20, l=10, r=10))
            st.plotly_chart(fig, use_container_width=True)

            cols = [
                "task_id",
                "task_name",
                "subject",
                "task_type",
                "deadline",
                "difficulty",
                "estimated_hours",
                "priority_score",
                "priority_level",
                "deadline_status",
            ]
            st.dataframe(pending[cols], use_container_width=True, hide_index=True)

    with tab_deadlines:
        _render_upcoming_deadlines(evaluated)


def _render_upcoming_deadlines(evaluated: pd.DataFrame) -> None:
    """Render upcoming deadlines breakdown."""
    st.subheader("⏰ Urgent & Upcoming Academic Deadlines")
    pending = evaluated[evaluated["status"] == "Pending"].copy() if not evaluated.empty else evaluated
    if pending.empty:
        st.success("No pending deadlines!")
        return

    window = st.slider("Show deadlines within next (days)", min_value=1, max_value=30, value=10)
    upcoming = pending[pending["days_remaining"] <= window].sort_values("days_remaining")

    overdue_cnt = int((pending["days_remaining"] < 0).sum())
    due_48h = int(((pending["days_remaining"] >= 0) & (pending["days_remaining"] <= 2)).sum())
    due_week = int(((pending["days_remaining"] >= 0) & (pending["days_remaining"] <= 7)).sum())

    k1, k2, k3 = st.columns(3)
    k1.metric("Overdue Tasks", overdue_cnt)
    k2.metric("Due Within 48 Hours", due_48h)
    k3.metric("Due Within 7 Days", due_week)

    if upcoming.empty:
        st.info(f"No tasks due within {window} days.")
    else:
        fig = px.bar(
            upcoming,
            x="days_remaining",
            y="task_name",
            orientation="h",
            color="priority_level",
            color_discrete_map=PRIORITY_COLORS,
            text="deadline_status",
            labels={"days_remaining": "Days Remaining", "task_name": "Task"},
            title=f"Deadlines Within Next {window} Days",
        )
        fig.update_layout(height=340, margin=dict(t=40, b=20, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            upcoming[
                ["task_id", "task_name", "subject", "task_type", "deadline", "days_remaining", "priority_level", "deadline_status"]
            ],
            use_container_width=True,
            hide_index=True,
        )


def page_daily_planner(agent: SmartStudyPlannerAgent) -> None:
    """Render Smart Daily Study Planner page."""
    st.title("📅 Smart Daily Study Planner")
    st.caption("Stage 2 & 3 (Decision & Action): Automatically generate a realistic daily timetable within available hours.")

    profile = agent.data_manager.load_student_profile()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        plan_date = st.date_input("Select Study Date", value=date.today())
    with c2:
        avail_hours = st.number_input(
            "Available Study Hours",
            min_value=0.0,
            max_value=16.0,
            value=float(profile["daily_study_hours"]),
            step=0.5,
        )
    with c3:
        start_time = st.text_input("Start Time (HH:MM)", value=str(profile["preferred_start_time"]))
    with c4:
        break_mins = st.selectbox("Break Between Sessions", [0, 10, 15, 20, 30], index=2)

    bundle = agent.run_cycle(
        plan_date=plan_date,
        available_hours=avail_hours,
        start_time=start_time,
        break_minutes=break_mins,
        save_outputs=True,
        reference_date=plan_date,
    )
    sched = bundle.schedule_result

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Available Capacity", f"{sched.available_hours:.1f} hrs")
    m2.metric("Scheduled Study Time", f"{sched.scheduled_study_hours:.1f} hrs", f"{sched.utilization_pct:.0f}% used")
    m3.metric("Break Time Included", f"{sched.break_minutes_total} mins")
    m4.metric("Remaining Pending", f"{len(sched.deferred_tasks_df)} task(s)")

    if sched.insufficient_hours:
        st.warning(f"⚠️ {sched.message}")
    else:
        st.success(f"✅ {sched.message}")

    if not sched.schedule_df.empty:
        st.subheader(f"🕒 Generated Timetable for {sched.plan_date}")
        # Build Plotly horizontal timeline
        timeline_rows = []
        base_d = date.fromisoformat(sched.plan_date)
        for _, r in sched.schedule_df.iterrows():
            s_dt = datetime.combine(base_d, datetime.strptime(r["start_time"], "%H:%M").time())
            e_dt = datetime.combine(base_d, datetime.strptime(r["end_time"], "%H:%M").time())
            timeline_rows.append(
                {
                    "Slot": f"{r['start_time']}–{r['end_time']} | {r['task_name']}",
                    "Start": s_dt,
                    "End": e_dt,
                    "Category": r["priority_level"] if r["entry_type"] == "Study" else "Break",
                    "Subject": r["subject"],
                    "Hours": r["duration_hours"],
                }
            )
        tl_df = pd.DataFrame(timeline_rows)
        color_map = {**PRIORITY_COLORS, "Break": "#64748b"}
        fig_tl = px.timeline(
            tl_df,
            x_start="Start",
            x_end="End",
            y="Slot",
            color="Category",
            color_discrete_map=color_map,
            category_orders={"Slot": tl_df["Slot"].tolist()},
            hover_data=["Subject", "Hours"],
            title="Daily Study Schedule & Break Blocks",
        )
        fig_tl.update_yaxes(autorange="reversed")
        fig_tl.update_layout(height=250, margin=dict(t=40, b=15, l=10, r=10))
        st.plotly_chart(fig_tl, use_container_width=True)

        st.dataframe(
            sched.schedule_df[
                [
                    "slot_order",
                    "start_time",
                    "end_time",
                    "entry_type",
                    "task_id",
                    "task_name",
                    "subject",
                    "priority_level",
                    "duration_hours",
                    "notes",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        csv_bytes = sched.schedule_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Daily Timetable CSV",
            data=csv_bytes,
            file_name=f"study_schedule_{sched.plan_date}.csv",
            mime="text/csv",
            type="primary",
        )

    if not sched.deferred_tasks_df.empty:
        st.subheader("📌 Remaining Tasks Kept in Pending List")
        st.caption("These tasks exceed today's remaining study capacity and will be prioritized on subsequent days.")
        st.dataframe(
            sched.deferred_tasks_df[
                ["task_id", "task_name", "subject", "deadline", "estimated_hours", "priority_score", "priority_level"]
            ],
            use_container_width=True,
            hide_index=True,
        )


def page_reports_analytics(agent: SmartStudyPlannerAgent, bundle) -> None:
    """Render Reports & Analytics page with charts and CSV exports."""
    st.title("📈 Reports & Study Analytics")
    evaluated = bundle.evaluated_tasks_df
    workload = bundle.subject_workload_df
    pdist = bundle.priority_distribution_df
    metrics = bundle.summary_metrics

    tab_charts, tab_export = st.tabs(["📊 Analytics Dashboard", "💾 Exported Reports & CSV Output"])

    with tab_charts:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Completed vs Pending Tasks")
            comp_df = pd.DataFrame(
                [
                    {"Status": "Completed", "Tasks": metrics["completed_tasks"], "Hours": metrics["total_completed_hours"]},
                    {"Status": "Pending", "Tasks": metrics["pending_tasks"], "Hours": metrics["total_pending_hours"]},
                ]
            )
            fig_comp = px.bar(
                comp_df,
                x="Status",
                y="Tasks",
                color="Status",
                text="Tasks",
                color_discrete_map={"Completed": "#16a34a", "Pending": "#f59e0b"},
                hover_data=["Hours"],
            )
            fig_comp.update_layout(showlegend=False, height=320, margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_comp, use_container_width=True)

        with c2:
            st.subheader("Pending Priority Distribution")
            fig_pd = px.pie(
                pdist,
                names="priority_level",
                values="task_count",
                color="priority_level",
                color_discrete_map=PRIORITY_COLORS,
                hole=0.45,
            )
            fig_pd.update_layout(height=320, margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_pd, use_container_width=True)

        st.subheader("📚 Subject-Wise Workload (Tasks & Study Hours)")
        if workload.empty:
            st.info("No subject data available.")
        else:
            fig_wl = go.Figure()
            fig_wl.add_trace(
                go.Bar(name="Pending Hours", x=workload["subject"], y=workload["pending_hours"], marker_color="#2563eb")
            )
            fig_wl.add_trace(
                go.Bar(
                    name="Completed Hours",
                    x=workload["subject"],
                    y=(workload["total_hours"] - workload["pending_hours"]).round(2),
                    marker_color="#16a34a",
                )
            )
            fig_wl.update_layout(barmode="stack", height=290, xaxis_tickangle=-22, margin=dict(t=20, b=50, l=10, r=10))
            st.plotly_chart(fig_wl, use_container_width=True)
            st.dataframe(workload, use_container_width=True, hide_index=True)

    with tab_export:
        st.subheader("💾 Export CSV Study Reports")
        if st.button("🔄 Regenerate & Save All CSV Reports Now", type="primary"):
            exported = agent.report_generator.export_reports(
                evaluated_df=evaluated,
                schedule_result=bundle.schedule_result,
                student_profile=bundle.student_profile,
            )
            st.success(f"Saved {len(exported)} CSV report files to `reports/`.")

        st.markdown("#### Generated CSV Files in `reports/`")
        for label, path in bundle.exported_files.items():
            st.write(f"- **{label}**: `{path}`")

        st.divider()
        c_dl1, c_dl2, c_dl3 = st.columns(3)
        with c_dl1:
            st.download_button(
                "⬇️ Prioritized Tasks CSV",
                data=evaluated.to_csv(index=False).encode("utf-8"),
                file_name="prioritized_tasks_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c_dl2:
            st.download_button(
                "⬇️ Subject Workload CSV",
                data=workload.to_csv(index=False).encode("utf-8"),
                file_name="subject_workload_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c_dl3:
            st.download_button(
                "⬇️ Latest Schedule CSV",
                data=bundle.schedule_result.schedule_df.to_csv(index=False).encode("utf-8"),
                file_name="latest_daily_schedule.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.markdown("#### Preview: `reports/study_summary_report.csv`")
        summary_csv_path = agent.data_manager.reports_dir / "study_summary_report.csv"
        if summary_csv_path.exists():
            st.dataframe(pd.read_csv(summary_csv_path), use_container_width=True, hide_index=True)

        st.markdown("#### Preview: `reports/prioritized_tasks_report.csv`")
        st.dataframe(
            evaluated[
                ["task_id", "task_name", "subject", "task_type", "deadline", "priority_score", "priority_level", "status"]
            ],
            use_container_width=True,
            hide_index=True,
        )


def main() -> None:
    """Application entry point."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    agent = get_agent()
    ensure_initial_data(agent)

    selected_page, daily_hours, plan_date, start_time, break_mins = render_sidebar(agent)
    bundle = agent.run_cycle(
        plan_date=plan_date,
        available_hours=daily_hours,
        start_time=start_time,
        break_minutes=break_mins,
        save_outputs=True,
    )

    if selected_page == "📊 Dashboard":
        page_dashboard(bundle)
    elif selected_page == "➕ Add Academic Task":
        page_add_task(agent)
    elif selected_page == "📋 Task Management":
        page_task_management(agent, bundle)
    elif selected_page == "🎯 Priority & Deadlines":
        page_priority_and_deadlines(bundle)
    elif selected_page == "📅 Daily Study Planner":
        page_daily_planner(agent)
    elif selected_page == "📈 Reports & Analytics":
        page_reports_analytics(agent, bundle)


if __name__ == "__main__":
    main()
