# Cadence — Integrated Python Productivity Management System

**Cadence** is a single-application Python productivity tracker that combines interactive **Task** management, deadline-aware priority escalation, atomic JSON storage with CSV export, Pandas productivity analytics, and Matplotlib visual insights.

| Field | Details |
| :--- | :--- |
| **Student** | Sagar Banik |
| **Roll Number** | `2601060038` |
| **Program** | BCA (AI & DS) — Semester 1, K.R. Mangalam University, Gurugram |
| **Course** | Programming for Problem Solving Using Python (`CSE101`, `Sec-C`) |
| **Instructor / Coordinator** | Vibha Kushwaha / Lucky Verma |

---

## Key Features

- **Unified Interactive CLI (`main.py`)**: Add, view, filter, search, update, complete, reopen, and delete Tasks from one clean menu.
- **Smart Priority Escalation**: Stores each Task's **Base Priority** (`Low`, `Medium`, `High`, `Critical`) and computes **Effective Priority** dynamically (+1 tier within 2 days of deadline; `Critical` + `[OVERDUE]` when past due).
- **5 Canonical Categories**: `Academic`, `Coding`, `Project`, `Personal`, and `Health` (matched case-insensitively so typos never fragment analytics).
- **Safe Persistence**: Atomic JSON saves (`tempfile` + `os.replace`), non-destructive `.bak` backup recovery for corrupt files, non-reused Task IDs, and one-click CSV export.
- **Pandas Productivity Analytics**: Computes completion rate, On-Time Completion rate, Overdue count, logged effort hours, Estimation Accuracy, peak productivity weekday, and automated plain-English insights.
- **4 Labelled Matplotlib Charts**: Exported at 180 DPI to `outputs/charts/`.
- **58 Automated Tests (`pytest`)**: Covers valid, invalid, and boundary inputs plus exception handling.

---

## Quick Start

### Option A — Using `uv` (recommended)
```bash
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
.venv/bin/python main.py
```

### Option B — Using standard `pip`
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Running Tests & Regenerating the PDF Report
```bash
# Run all 58 valid, invalid, and boundary tests
.venv/bin/pytest -v

# Regenerate the minimal Capstone PDF report
.venv/bin/python report/generate_report.py
```

---

## Project Structure

```text
projects/
├── main.py                              # Unified application entry point
├── cadence/
│   ├── exceptions.py                    # Custom domain exceptions
│   ├── models.py                        # Task dataclass, validation, priority rules
│   ├── storage.py                       # Atomic JSON I/O, .bak recovery, CSV export
│   ├── manager.py                       # CRUD, search, filter, status lifecycle
│   ├── analytics.py                     # Pandas Productivity Summary & insights
│   ├── visualizer.py                    # 4 labelled Matplotlib PNG charts
│   └── cli.py                           # Interactive menu-driven CLI
├── data/
│   ├── sample_tasks.json                # 40-task 6-week BCA AI & DS sample dataset
│   └── tasks.json                       # Live working storage file
├── docs/
│   ├── adr/                             # Architecture Decision Records (0001, 0002)
│   ├── phase1_design_plan.md            # Phase 1 system plan & schema
│   └── cli_output_traces.txt            # Real captured CLI, recovery, & pytest traces
├── outputs/
│   ├── charts/                          # Generated PNG charts
│   └── tasks_export.csv                 # Exported CSV snapshot
├── report/
│   ├── generate_report.py               # Reproducible minimal PDF generator
│   └── Cadence_Capstone_Report.pdf      # Final submission-ready PDF report
├── tests/                               # 58 pytest unit & boundary tests
├── GLOSSARY.md                          # Canonical domain language
├── pyproject.toml
└── requirements.txt
```

---

## Visual Insights Preview (Sample 40-Task Dataset)

| Weekly Trend | Category Breakdown |
| :---: | :---: |
| ![Weekly Trend](outputs/charts/01_weekly_completion_trend.png) | ![Category Breakdown](outputs/charts/02_category_status_breakdown.png) |

| On-Time vs. Late by Priority | Estimated vs. Actual Effort |
| :---: | :---: |
| ![Priority Timeliness](outputs/charts/03_priority_ontime_vs_late.png) | ![Effort Comparison](outputs/charts/04_effort_estimated_vs_actual.png) |
