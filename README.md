# Productivity Management System Using Python

A clean, modular Python command-line application for managing daily student tasks, persisting records in CSV, analyzing productivity trends with Pandas, and generating visual charts with Matplotlib.

| Project Information | Details |
| :--- | :--- |
| **Student Name** | Sagar Banik |
| **Roll Number** | `2601060038` |
| **Program** | BCA (AI & DS) — Semester 1 |
| **University** | K.R. Mangalam University, Gurugram |
| **Course** | Programming for Problem Solving Using Python (`CSE101`, `Sec-C`) |
| **Instructor** | Vibha Kushwaha |

---

## Features

1. **Add New Task** — Enter task name, description, category (`Academic`, `Personal`, `Project`, etc.), priority (`High`, `Medium`, `Low`), due date (`YYYY-MM-DD`), and status (`Pending`, `In Progress`, `Completed`).
2. **View All Tasks** — Print all saved tasks in a clean formatted table (`ID`, `Task`, `Category`, `Priority`, `Due Date`, `Status`, `Completed`).
3. **Update Task** — Edit any field or update a task's status by ID (press Enter to keep existing values; completion dates are tracked automatically).
4. **Delete Task** — Remove unwanted tasks by ID with `y/n` confirmation.
5. **Search Task** — Case-insensitive keyword search across task titles, descriptions, and categories.
6. **View Productivity Report** — Analyze `data/tasks.csv` with Pandas to display total tasks, completed/pending/in-progress counts, completion rate (`%`), category-wise completion breakdown, and priority distribution.
7. **Generate Charts** — Generate and save 4 labelled Matplotlib PNG charts in `charts/`.
8. **Exit** — Safely close the application (`Ctrl+C` and `EOF` are also handled cleanly).

---

## Python Concepts & Libraries Used

| Concept / Library | How It Is Used in This Project |
| :--- | :--- |
| **Variables & Data Types** | Store task titles, descriptions, dates, integer IDs, and status strings |
| **Lists & Dictionaries** | Represent each task as a dictionary and manage the task collection as a list |
| **Conditional Statements** | Route menu choices (`1–8`), validate priority/status, and handle completion dates |
| **Loops (`while`, `for`)** | Keep the interactive menu running and process/display task records |
| **User-Defined Functions & Modules** | Split responsibilities cleanly across `main.py`, `tasks.py`, `storage.py`, and `analytics.py` |
| **File Handling (`csv`)** | Load and save records persistently in `data/tasks.csv` |
| **Exception Handling (`try/except`)** | Catch invalid dates, wrong priorities/statuses, bad menu inputs, missing files, and corrupt CSV rows |
| **Pandas** | Load `data/tasks.csv` into a DataFrame for productivity metrics and grouping |
| **Matplotlib** | Generate 4 productivity charts saved cleanly as PNG files |

---

## Project Structure

```text
projects/
├── main.py              # Menu loop and application entry point
├── tasks.py             # Add, view, update, delete, search, and input validation functions
├── storage.py           # CSV file load/save helpers and corrupt-row skipping
├── analytics.py         # Pandas productivity report and Matplotlib chart generation
├── test_app.py          # Verification script for valid, invalid, and boundary inputs
├── requirements.txt     # Minimal dependencies (pandas, matplotlib)
├── data/
│   └── tasks.csv        # Sample 15-task student dataset
├── charts/              # Generated Matplotlib productivity charts (PNG)
│   ├── status_pie_chart.png
│   ├── category_bar_chart.png
│   ├── priority_bar_chart.png
│   └── completion_trend_line.png
└── screenshots/         # Real terminal execution & testing screenshots
    ├── menu.png
    ├── view_all.png
    ├── reports.png
    ├── charts.png
    ├── test_1.png
    └── test_2.png
```

---

## Setup & Execution Steps

### Linux / macOS
```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python main.py

# 4. Run the verification tests
python test_app.py
```

### Windows (Command Prompt / PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
python test_app.py
```

---

## Testing & Exception Handling

Run `python test_app.py` to verify valid inputs, invalid inputs, and boundary cases:
- **Valid Inputs**: `YYYY-MM-DD` date checks, case-insensitive priority/status normalization, CSV save/load round-trip, and full 15-task analytics.
- **Error Handling**: Invalid calendar dates (`2026-02-30`, `12/05/2026`), incorrect priority (`Urgent`), invalid status (`Done`), missing CSV file (starts cleanly with `[]`), and malformed CSV rows (skipped with a warning without crashing).
- **Boundary Conditions**: Empty dataset (`0` tasks) and open-only dataset (`0` completed tasks generate 3 charts and safely skip the completion trend line chart).

---

## Application Screenshots

| Main Menu | View All Tasks |
| :---: | :---: |
| ![Main Menu](screenshots/menu.png) | ![View All Tasks](screenshots/view_all.png) |

| Productivity Report | Chart Generation & Exit |
| :---: | :---: |
| ![Productivity Report](screenshots/reports.png) | ![Chart Generation](screenshots/charts.png) |

| Verification Tests (Part 1) | Verification Tests (Part 2) |
| :---: | :---: |
| ![Tests Part 1](screenshots/test_1.png) | ![Tests Part 2](screenshots/test_2.png) |

---

## Generated Productivity Charts

| Status Distribution (Pie Chart) | Category Breakdown (Bar Chart) |
| :---: | :---: |
| ![Status Pie Chart](charts/status_pie_chart.png) | ![Category Bar Chart](charts/category_bar_chart.png) |

| Priority Distribution (Bar Chart) | Task Completion Over Time (Line Chart) |
| :---: | :---: |
| ![Priority Bar Chart](charts/priority_bar_chart.png) | ![Completion Trend Line](charts/completion_trend_line.png) |
