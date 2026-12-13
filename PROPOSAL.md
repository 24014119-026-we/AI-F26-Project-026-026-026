# Smart Study Planner Agent

## Team

| Name | Roll Number | GitHub |
|---|---|---|
| Tayyab Ali | 24014119-026 | Add GitHub username |
| Hussnain | 24014119-028 | Add GitHub username |
| Hassan Jamil | 24014119-039 | 24014119-026-we |

## Idea

**One sentence:** An intelligent study planning agent that analyzes students' assignments, quizzes, exams and deadlines, then creates a prioritized daily study schedule.

**Who uses it and why:** University students who have multiple assignments, quizzes and exams often find it difficult to manage their study time. This agent helps them organize academic tasks, identify urgent work and create a realistic daily study plan.

## Agent Design

**What it perceives (input):**

The agent takes information from students, including:
- Assignment and task names.
- Subject names.
- Submission deadlines.
- Task difficulty levels.
- Estimated completion time.
- Available daily study hours.

**How it decides:**

The agent analyzes the collected information and calculates task priorities using deadlines, difficulty and estimated time.

It gives higher priority to tasks with closer deadlines and higher difficulty. It also checks the available study hours and selects tasks that can realistically fit into the student's schedule.

If a task cannot fit into the available time, it remains in the pending task list.

**What it does (output / action):**

The agent generates:
- A prioritized list of academic tasks.
- A daily study timetable.
- A list of urgent and upcoming deadlines.
- A report of completed and pending tasks.

It also saves the generated study plan in a CSV file so students can access it later.

### Diagram

```mermaid
flowchart TD
    A["Start Study Planner Agent"] --> B["Collect Student Information"]
    B --> C["Read Tasks, Deadlines and Difficulty"]
    C --> D["Analyze Available Study Hours"]
    D --> E["Calculate Task Priorities"]
    E --> F["Sort Tasks by Priority"]
    F --> G["Generate Daily Study Schedule"]
    G --> H{"Is Available Time Enough?"}
    H -- "Yes" --> I["Add Tasks to Daily Schedule"]
    H -- "No" --> J["Keep Remaining Tasks Pending"]
    I --> K["Generate Study Report"]
    J --> K
    K --> L["Save Schedule and Report"]
    L --> M["Display Final Study Plan"]
```

## Tools and Libraries

| Need | What we will use |
|---|---|
| Programming language | Python |
| Collecting student information | Python input and CSV files |
| Data processing | Pandas |
| Date and deadline handling | Python datetime |
| Priority calculation | Python conditional statements and sorting |
| Saving study plans | CSV files |
| Displaying reports | Terminal output and Pandas |

## How to Run It

```bash
pip install -r requirements.txt
python main.py
```

The agent will ask the student to enter academic tasks, deadlines, difficulty levels and available study hours. It will then generate a prioritized study schedule and save the report.

## Constraints Check

- [x] Runs from a Python script on a local computer.
- [x] Uses Python libraries and does not require automation platforms.
- [x] Does not require GitHub Actions or a hosting service.
- [x] Includes a plan to provide `requirements.txt` and README documentation.
- [x] Does not require API keys.
- [x] Can be demonstrated in approximately five minutes using sample student tasks.
- [x] Has three main agent stages: perceiving, deciding and acting.

## Plan

| Milestone | Goal | Owner |
|---|---|---|
| 1 | Collect student information and academic tasks | Tayyab Ali |
| 2 | Develop task priority calculation and deadline analysis | Hussnain |
| 3 | Generate daily study schedules and reports | Hassan Jamil |
| 4 | Testing, README, requirements.txt and final improvements | Everyone |

## Risks

| What could go wrong | What we will do about it |
|---|---|
| Incorrect deadlines entered by students | Validate dates before processing tasks. |
| Too many tasks for available study hours | Prioritize urgent tasks and keep remaining tasks pending. |
| Unrealistic study schedules | Consider task duration and available hours when generating the timetable. |
| Incorrect priority calculation | Test the priority system with different sample tasks. |
| Missing or incorrect student information | Validate required inputs before generating the schedule. |
| Limited development time | Focus first on task collection, prioritization and schedule generation. |
