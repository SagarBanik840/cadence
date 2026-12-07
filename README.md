# Productivity Management System Using Python

A clean, bare-bones Python application for managing daily student tasks, saving records in CSV, analyzing productivity with Pandas, and generating visual charts with Matplotlib.

| Field | Details |
| :--- | :--- |
| **Student** | Sagar Banik |
| **Roll Number** | `2601060038` |
| **Program** | BCA (AI & DS) — Semester 1, K.R. Mangalam University, Gurugram |
| **Course** | Programming for Problem Solving Using Python (`CSE101`, `Sec-C`) |
| **Instructor / Coordinator** | Vibha Kushwaha / Lucky Verma |

---

## Features (8-Option Menu)

1. **Add New Task** — Enter task name, description, category, priority (`High`/`Medium`/`Low`), due date (`YYYY-MM-DD`), and status.
2. **View All Tasks** — Display all stored tasks in a formatted table.
3. **Update Task** — Update any task detail or status by ID (press Enter to keep existing values).
4. **Delete Task** — Remove a task by ID with confirmation.
5. **Search Task** — Case-insensitive keyword search across task name, description, and category.
6. **View Productivity Report** — Pandas summary of total, completed, pending, in-progress tasks, completion rate, category breakdown, and priority distribution.
7. **Generate Charts** — Creates 4 labelled PNG charts in `charts/`.
8. **Exit** — Safely exits the application.

---

## Quick Start

### 1. Create virtual environment & install dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the application
```bash
python main.py
```

### 3. Run the verification tests
```bash
python test_app.py
```

---

## Project Structure

```text
projects/
├── main.py              # Menu loop and application entry point
├── tasks.py             # Task CRUD, search, and input validation functions
├── storage.py           # CSV file loading, saving, and error handling
├── analytics.py         # Pandas productivity report and Matplotlib charts
├── test_app.py          # Plain-Python tests (valid, invalid, and boundary inputs)
├── requirements.txt     # pandas and matplotlib
├── data/
│   └── tasks.csv        # Sample 15-task student dataset
└── charts/
    ├── status_pie_chart.png
    ├── category_bar_chart.png
    ├── priority_bar_chart.png
    └── completion_trend_line.png
```

---

## Generated Charts Preview

| Status Distribution | Category Breakdown |
| :---: | :---: |
| ![Status Pie Chart](charts/status_pie_chart.png) | ![Category Bar Chart](charts/category_bar_chart.png) |

| Priority Distribution | Completion Over Time |
| :---: | :---: |
| ![Priority Bar Chart](charts/priority_bar_chart.png) | ![Completion Trend Line](charts/completion_trend_line.png) |
