# Phase 1: System Design and Planning — Cadence

## 1. Problem Statement & Objectives

Students and individuals often track tasks across scattered notes or simple to-do lists that cannot answer two practical questions: *what needs attention right now?* and *how productive have I actually been over the past few weeks?*

**Cadence** is an integrated, single-application Python productivity management system designed to solve this by combining:
1. Structured **Task** management (add, view, update, complete, delete, search, and filter).
2. Automatic deadline-aware prioritization (**Base Priority** to **Effective Priority**) and **Overdue** detection.
3. Reliable local JSON storage with atomic saves, corrupt-file recovery, and optional CSV export.
4. **Productivity Summary** analytics using Pandas and four labelled Matplotlib charts.

---

## 2. Task Data Model (Fields & Validation Rules)

Each Task is stored with 11 validated fields:

| Field | Type | Required | Constraints / Rules |
| :--- | :--- | :--- | :--- |
| `id` | `int` | Yes | Positive sequential integer (`1, 2, 3, ...`), never reused after deletion. |
| `title` | `str` | Yes | Non-blank text, `3` to `100` characters. Duplicate titles are allowed. |
| `description` | `str` | No | Optional notes, `0` to `300` characters (defaults to `""`). |
| `category` | `str` | Yes | One of the 5 canonical Categories (matched case-insensitively). |
| `base_priority` | `str` | Yes | User-selected Base Priority: `Low`, `Medium`, `High`, or `Critical`. |
| `due_date` | `str` | Yes | ISO date `YYYY-MM-DD`. Must be `>= today` when creating a new Task. |
| `status` | `str` | Yes | Stored lifecycle Status: `Pending`, `In Progress`, or `Completed`. |
| `estimated_minutes` | `int` | Yes | Planned Estimated Effort in whole minutes (`1` to `1440`). |
| `created_at` | `str` | Yes | ISO date `YYYY-MM-DD` recorded when the Task is created. |
| `completed_at` | `str \| null` | Conditional | `YYYY-MM-DD` when `status == "Completed"`; `null` otherwise. |
| `actual_minutes` | `int \| null` | Conditional | Logged Actual Effort (`1` to `1440`) when `Completed`; `null` otherwise. |

### Derived Fields (Computed at Read Time)
- **Overdue**: `True` when `status != "Completed"` and `due_date < today`.
- **Effective Priority**: Computed from `base_priority` and days remaining until `due_date`.
- **On-Time Completion / Late Completion**: For Completed Tasks, `completed_at <= due_date` is an On-Time Completion; otherwise it is a Late Completion.

---

## 3. Category Logic

Cadence enforces a curated set of **5 canonical Categories**:
- `Academic` — lectures, coursework, assignments, exam preparation.
- `Coding` — programming practice, labs, debugging, algorithms.
- `Project` — capstone milestones, documentation, version control.
- `Personal` — daily errands, organization, admin tasks.
- `Health` — exercise, sleep habits, wellness routines.

Input is matched case-insensitively (for example, `coding` is normalized to `Coding`), and unknown categories are rejected with a clear list of valid choices so typos never split analytics summaries or charts.

---

## 4. Priority Escalation Rules

Every Task keeps the user's chosen **Base Priority** untouched in storage. For incomplete Tasks, Cadence computes an **Effective Priority** based on `days_left = due_date - today`:

| Condition | Escalation Rule | Example |
| :--- | :--- | :--- |
| `status == "Completed"` | No escalation (stays Base Priority) | `Medium -> Medium` |
| `days_left < 0` (Overdue) | Escalates to `Critical` + `[OVERDUE]` badge | `Low -> Critical` |
| `0 <= days_left <= 2` (Due Soon) | Escalates by +1 tier (capped at `Critical`) | `Medium -> High` |
| `days_left > 2` (Upcoming) | No escalation (stays Base Priority) | `Low -> Low` |

### Display Sorting Order
Incomplete Tasks always appear before Completed Tasks, sorted by:
1. **Effective Priority** (`Critical` -> `High` -> `Medium` -> `Low`)
2. **Due Date** (earliest first)
3. **Task ID** (lowest first)

---

## 5. Status Lifecycle & Edge-Case Rules

```
  [Pending] <---> [In Progress] <---> [Completed]
```

- **Completing a Task**: Sets `status = "Completed"`, records `completed_at = today`, and prompts for `actual_minutes` (defaulting to `estimated_minutes` if left blank).
- **Reopening a Task**: Moving a `Completed` Task back to `Pending` or `In Progress` clears `completed_at` and `actual_minutes` back to `null`.
- **Editing an Overdue Task**: Keeping an already-overdue Task's unchanged `due_date` is allowed; changing `due_date` to a *new* past date on an incomplete Task is rejected.
- **Deleting a Task**: Requires confirmation (`y/N`) and permanently removes the Task without reusing its ID.

---

## 6. Storage Strategy & Modular Architecture

- **Primary Storage**: `data/tasks.json` storing `{"next_id": <int>, "tasks": [...]}`.
- **Atomic Writes**: Changes are written to a temporary file in `data/` and swapped in using `os.replace()`, preventing partial writes.
- **Corrupt-File Recovery**: Malformed JSON raises `StorageError` and offers to back up the broken file to `tasks.json.bak` before reinitializing cleanly.
- **CSV Export**: Exports all stored and derived columns (`effective_priority`, `is_overdue`) to `outputs/tasks_export.csv`.

```
  main.py (Unified Entry Point)
     |
     v
  cadence/cli.py (Interactive Menu & Input Prompts)
     |
     +---> cadence/manager.py (Task CRUD, Search, Filter, Lifecycle)
     |        |---> cadence/models.py (Task Dataclass, Validation, Priority Rules)
     |        +---> cadence/storage.py (Atomic JSON I/O, Backup, CSV Export)
     |
     +---> cadence/analytics.py (Pandas Productivity Summary & Insights)
              +---> cadence/visualizer.py (4 Labelled Matplotlib PNG Charts)
```

---

## 7. Expected Output Formats

1. **CLI Task Table**: Clean ASCII-bordered table displaying ID, Title, Category, Base/Effective Priority, Due Date, Status (`[OVERDUE]` when late), and Estimated/Actual Effort.
2. **Productivity Summary (CLI & Report)**: Completion rate, On-Time Completion rate, Overdue count, hours logged, Estimation Accuracy, peak productivity weekday, Category & Priority breakdown tables, and 3–5 automated textual insights.
3. **Visualizations (`outputs/charts/`)**:
   - `01_weekly_completion_trend.png` — Weekly Tasks created vs. completed.
   - `02_category_status_breakdown.png` — Task Status breakdown across Categories.
   - `03_priority_ontime_vs_late.png` — On-Time vs. Late Completions by Base Priority.
   - `04_effort_estimated_vs_actual.png` — Estimated vs. Actual Effort (hours) by Category.
