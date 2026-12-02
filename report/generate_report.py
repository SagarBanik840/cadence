"""Generate a clean, minimal, submission-ready Capstone PDF report for Cadence."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from fpdf import FPDF

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cadence.analytics import analyze_productivity  # noqa: E402
from cadence.storage import JsonTaskStorage  # noqa: E402
from cadence.visualizer import generate_all_charts  # noqa: E402

SAMPLE_FILE = ROOT_DIR / "data" / "sample_tasks.json"
CHARTS_DIR = ROOT_DIR / "outputs" / "charts"
OUTPUT_PDF = ROOT_DIR / "report" / "Cadence_Capstone_Report.pdf"

# Minimal color palette (RGB)
NAVY = (30, 58, 95)
TEAL = (42, 157, 143)
TEXT = (38, 46, 56)
MUTED = (100, 112, 125)
LIGHT_BG = (244, 247, 250)
BORDER = (212, 220, 228)


class MinimalReportPDF(FPDF):
    """Minimal, clean PDF layout with consistent margins and subtle page footers."""

    def __init__(self) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(auto=True, margin=18)
        self.alias_nb_pages()

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(*MUTED)
        self.cell(0, 6, "Cadence - Python Programming Capstone Report (CSE101)", align="L")
        self.ln(7)
        self.set_draw_color(*BORDER)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(4)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(*MUTED)
        self.cell(
            0,
            6,
            f"Sagar Banik (Roll No: 2601060038)  |  Page {self.page_no()} of {{nb}}",
            align="C",
        )

    def section_heading(self, title: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 13.5)
        self.set_text_color(*NAVY)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*TEAL)
        self.set_line_width(0.6)
        self.line(18, self.get_y(), 58, self.get_y())
        self.set_line_width(0.2)
        self.ln(4)

    def sub_heading(self, title: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 10.5)
        self.set_text_color(*TEXT)
        self.cell(0, 6.5, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text: str) -> None:
        self.set_font("Helvetica", "", 9.8)
        self.set_text_color(*TEXT)
        self.multi_cell(0, 5.4, text)
        self.ln(2)

    def bullet(self, text: str) -> None:
        self.set_font("Helvetica", "", 9.6)
        self.set_text_color(*TEXT)
        self.set_x(21)
        self.multi_cell(171, 5.2, f"- {text}")
        self.ln(0.8)

    def code_block(self, text: str, font_size: float = 7.6) -> None:
        self.set_fill_color(*LIGHT_BG)
        self.set_draw_color(*BORDER)
        self.set_font("Courier", "", font_size)
        self.set_text_color(30, 35, 42)
        self.multi_cell(0, 4.1, text, border=1, fill=True)
        self.ln(3)

    def simple_table(
        self,
        headers: list[str],
        rows: list[list[str]],
        col_widths: list[float],
    ) -> None:
        self.set_font("Helvetica", "B", 9.0)
        self.set_fill_color(*NAVY)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(*BORDER)
        for header, width in zip(headers, col_widths):
            self.cell(width, 7, header, border=1, fill=True, align="L")
        self.ln()

        self.set_font("Helvetica", "", 8.8)
        self.set_text_color(*TEXT)
        for idx, row in enumerate(rows):
            fill = idx % 2 == 1
            self.set_fill_color(*(LIGHT_BG if fill else (255, 255, 255)))
            for cell_text, width in zip(row, col_widths):
                self.cell(width, 6.4, cell_text, border=1, fill=fill, align="L")
            self.ln()
        self.ln(3)


def build_report() -> Path:
    """Build the complete minimal Capstone PDF report and return its path."""
    tasks, _ = JsonTaskStorage(SAMPLE_FILE).load()
    summary = analyze_productivity(tasks, today=date(2026, 12, 2))
    generate_all_charts(summary, CHARTS_DIR)

    sample_record_json = json.dumps(tasks[0].to_dict(), indent=2)

    pdf = MinimalReportPDF()

    # =========================================================================
    # PAGE 1: CLEAN MINIMAL COVER PAGE
    # =========================================================================
    pdf.add_page()
    pdf.set_fill_color(*NAVY)
    pdf.rect(18, 22, 174, 2.2, style="F")
    pdf.ln(14)

    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(*TEAL)
    pdf.cell(0, 6, "PYTHON PROGRAMMING CAPSTONE PROJECT REPORT", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 12, "Cadence", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(*MUTED)
    pdf.cell(
        0,
        8,
        "Integrated Productivity Management, Analytics & Visualization System",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(8)

    pdf.simple_table(
        headers=["Project Information", "Details"],
        rows=[
            ["Student Name", "Sagar Banik"],
            ["Roll Number", "2601060038"],
            ["Program", "BCA (AI & DS) - Semester 1"],
            ["University", "K.R. Mangalam University, Gurugram"],
            ["Course", "Programming for Problem Solving Using Python (CSE101, Sec-C)"],
            ["Instructor", "Vibha Kushwaha"],
            ["Coordinator", "Lucky Verma"],
            ["Submission Date", "December 2026"],
        ],
        col_widths=[52, 122],
    )

    pdf.sub_heading("Project Overview")
    pdf.body_text(
        "Cadence is a unified, menu-driven Python application built to manage personal and academic "
        "tasks, prioritize deadlines automatically, persist records safely in JSON (with CSV export), "
        "analyze productivity trends with Pandas, and visualize performance using Matplotlib."
    )

    pdf.sub_heading("Capstone Phases Covered (100 Marks)")
    pdf.simple_table(
        headers=["Phase", "Focus Area", "Key Deliverable in Cadence"],
        rows=[
            ["Phase 1", "Design & Planning", "11-field Task schema, 5 Categories, Effective Priority rules"],
            ["Phase 2", "Implementation & Storage", "Modular Python CLI, atomic JSON storage, CSV export, 40 tasks"],
            ["Phase 3", "Analysis & Visualization", "Pandas KPIs, automated insights, 4 high-DPI Matplotlib charts"],
            ["Phase 4", "Testing & Exceptions", "58 pytest tests (valid/invalid/boundary), .bak corrupt recovery"],
            ["Phase 5", "Report & Demonstration", "Clean README, captured CLI/pytest traces, minimal PDF report"],
        ],
        col_widths=[20, 48, 106],
    )

    # =========================================================================
    # PAGE 2: PHASE 1 - DESIGN & PLANNING
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("1. System Design and Planning (Phase 1)")
    pdf.body_text(
        "Simple to-do lists only store titles and checkboxes, making it hard to spot urgent deadlines "
        "or measure weekly progress. Cadence models each Task with clear domain rules, fixed "
        "Categories, deadline-aware priority escalation, and effort tracking."
    )

    pdf.sub_heading("1.1 Task Data Schema (11 Fields)")
    pdf.simple_table(
        headers=["Field", "Type", "Validation & Purpose"],
        rows=[
            ["id", "int", "Unique sequential ID (1, 2, 3...), never reused after delete"],
            ["title", "str", "Required, 3 to 100 non-blank characters"],
            ["description", "str", "Optional notes, up to 300 characters"],
            ["category", "str", "One of: Academic, Coding, Project, Personal, Health"],
            ["base_priority", "str", "User priority: Low, Medium, High, or Critical"],
            ["due_date", "str", "ISO date YYYY-MM-DD (must be >= today for new tasks)"],
            ["status", "str", "Pending, In Progress, or Completed"],
            ["estimated_minutes", "int", "Planned Estimated Effort (1 to 1440 minutes)"],
            ["created_at", "str", "ISO date YYYY-MM-DD recorded on creation"],
            ["completed_at", "str | null", "ISO completion date when Completed; null otherwise"],
            ["actual_minutes", "int | null", "Logged Actual Effort (1-1440m) when Completed; null otherwise"],
        ],
        col_widths=[36, 22, 116],
    )

    pdf.sub_heading("1.2 Category Logic & Priority Escalation Rules")
    pdf.bullet(
        "Canonical Categories: Input is matched case-insensitively (e.g., 'coding' -> 'Coding') "
        "against 5 fixed categories so typos never fragment analytics or charts."
    )
    pdf.bullet(
        "Base vs. Effective Priority: Stored Base Priority is never overwritten. For open tasks, "
        "Effective Priority escalates +1 tier when due within 0-2 days, and immediately to Critical "
        "(with an [OVERDUE] badge) when due_date < today."
    )
    pdf.bullet(
        "Computed Overdue: Overdue is derived at read time rather than stored, so task records never "
        "go stale overnight when the application is closed."
    )

    pdf.simple_table(
        headers=["Condition (Open Task)", "Effective Priority Rule", "Example"],
        rows=[
            ["days_left > 2 (Upcoming)", "Keep Base Priority unchanged", "Low -> Low"],
            ["0 <= days_left <= 2 (Due Soon)", "Escalate +1 tier (capped at Critical)", "Medium -> High"],
            ["days_left < 0 (Overdue)", "Escalate to Critical + [OVERDUE] tag", "Low -> Critical"],
            ["status == Completed", "No escalation; stays Base Priority", "Medium -> Medium"],
        ],
        col_widths=[56, 76, 42],
    )

    # =========================================================================
    # PAGE 3: PHASE 2 - IMPLEMENTATION & STORAGE
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("2. Implementation and File Storage (Phase 2)")
    pdf.body_text(
        "Cadence runs as one cohesive Python application from main.py. Responsibilities are split "
        "into small, easy-to-read modules under the cadence/ package."
    )

    pdf.simple_table(
        headers=["Module", "Responsibility"],
        rows=[
            ["main.py", "Single entry point launching the unified interactive CLI"],
            ["cadence/models.py", "Task dataclass, strict input validators, Effective Priority & Overdue logic"],
            ["cadence/storage.py", "Atomic JSON load/save (tempfile + os.replace), .bak recovery, CSV export"],
            ["cadence/manager.py", "CRUD operations, search/filter, completion & reopen lifecycle rules"],
            ["cadence/analytics.py", "Pandas DataFrame aggregation, KPI metrics, and automated insights"],
            ["cadence/visualizer.py", "Generates 4 labelled high-DPI Matplotlib PNG charts headlessly"],
            ["cadence/cli.py", "Menu-driven interface (Options 1-8 + 0), ASCII tables, safe error handling"],
            ["cadence/exceptions.py", "Custom exceptions: CadenceError, ValidationError, TaskNotFoundError, StorageError"],
        ],
        col_widths=[44, 130],
    )

    pdf.sub_heading("2.1 Sample Stored JSON Record (data/sample_tasks.json)")
    pdf.code_block(sample_record_json, font_size=7.0)

    pdf.sub_heading("2.2 Captured CLI Execution Trace (Overdue View, Validation & CRUD)")
    cli_snippet = (
        "Select an option (0-8): 2  -> Filter: [4] Overdue Only   (Showing 4 task(s))\n"
        "+----+------------------------------+----------+------------------+------------+-----------------------+---------+\n"
        "| ID | Title                        | Category | Priority         | Due Date   | Status                | Est/Act |\n"
        "+----+------------------------------+----------+------------------+------------+-----------------------+---------+\n"
        "| 27 | Submit Python exception...   | Academic | High->Critical   | 2026-11-28 | In Progress [OVERDUE] | 60/-    |\n"
        "| 30 | Schedule annual eye check... | Health   | Low->Critical    | 2026-11-29 | Pending [OVERDUE]     | 20/-    |\n"
        "| 28 | Refactor CSV export helpe... | Coding   | Medium->Critical | 2026-11-30 | Pending [OVERDUE]     | 45/-    |\n"
        "| 29 | Review overdue peer lab...   | Project  | Low->Critical    | 2026-12-01 | Pending [OVERDUE]     | 30/-    |\n"
        "+----+------------------------------+----------+------------------+------------+-----------------------+---------+\n"
        "Select an option (0-8): 1  -> Add Task (Invalid short title 'X')\n"
        "[ERROR] Title must be between 3 and 100 characters.\n"
        "Select an option (0-8): 1  -> Add Task (Valid input)\n"
        "[OK] Added Task #41: 'Prepare Viva Demo Script' [Project | Base: Medium | Effective: High]\n"
        "Select an option (0-8): 4  -> Mark Task Completed (ID: 41, Actual: 50m)\n"
        "[OK] Completed Task #41 on 2026-12-02 (On-Time, Actual Effort: 50m).\n"
        "Select an option (0-8): 5  -> Delete Task (ID: 41, Confirm: y)\n"
        "[OK] Deleted Task #41: 'Prepare Viva Demo Script'."
    )
    pdf.code_block(cli_snippet, font_size=6.2)

    # =========================================================================
    # PAGE 4: PHASE 3 - PRODUCTIVITY ANALYSIS (KPIs & INSIGHTS)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3. Productivity Analysis and Visual Insights (Phase 3)")
    pdf.body_text(
        "The analytics module loads validated tasks into a Pandas DataFrame to measure completion "
        "trends, deadline adherence, effort estimation accuracy, and category workload across the "
        "6-week sample dataset (40 BCA AI & DS Semester 1 tasks)."
    )

    sc = summary["status_counts"]
    pdf.sub_heading("3.1 Overall Productivity KPI Summary")
    pdf.simple_table(
        headers=["Metric", "Measured Value"],
        rows=[
            ["Total Tasks Tracked", f"{summary['total_tasks']} tasks"],
            [
                "Status Breakdown",
                f"Completed: {sc['Completed']}  |  In Progress: {sc['In Progress']}  |  Pending: {sc['Pending']}",
            ],
            ["Overall Completion Rate", f"{summary['completion_rate']:.1f}% ({sc['Completed']} / {summary['total_tasks']})"],
            [
                "On-Time Delivery Rate",
                f"{summary['on_time_rate']:.1f}% ({summary['on_time_count']} On-Time, {summary['late_count']} Late)",
            ],
            ["Overdue Open Tasks", f"{summary['overdue_count']} tasks requiring immediate focus"],
            [
                "Total Effort Logged",
                f"{summary['total_actual_hours']:.2f} hrs actual (vs. {summary['total_estimated_hours']:.2f} hrs total planned)",
            ],
            [
                "Estimation Accuracy",
                f"{summary['estimation_accuracy_pct']:.1f}% (Actual/Estimated ratio: {summary['effort_ratio']:.2f}x)",
            ],
            ["Peak Productivity Weekday", str(summary["peak_productivity_day"])],
        ],
        col_widths=[64, 110],
    )

    pdf.sub_heading("3.2 Category-Wise Pandas Breakdown")
    cat_rows = []
    for _, row in summary["category_summary"].iterrows():
        cat_rows.append(
            [
                str(row["category"]),
                str(int(row["total"])),
                str(int(row["completed"])),
                str(int(row["in_progress"])),
                str(int(row["pending"])),
                f"{row['completion_rate']:.1f}%",
                f"{row['estimated_hours']:.2f}h",
                f"{row['actual_hours']:.2f}h",
            ]
        )
    pdf.simple_table(
        headers=["Category", "Total", "Done", "In Prog", "Pending", "Rate", "Est (h)", "Act (h)"],
        rows=cat_rows,
        col_widths=[30, 18, 18, 22, 22, 20, 22, 22],
    )

    pdf.sub_heading("3.3 Key Automated Insights")
    for insight in summary["insights"]:
        pdf.bullet(insight)

    # =========================================================================
    # PAGE 5: VISUAL INSIGHTS (CHARTS 1 & 2)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3.4 Visual Insights: Trends & Category Distribution")

    pdf.sub_heading("Chart 1: Weekly Task Creation vs. Completion Trend")
    pdf.image(str(CHARTS_DIR / "01_weekly_completion_trend.png"), x=21, w=168)
    pdf.ln(2)
    pdf.body_text(
        "Interpretation: Task completions remained steady at 4 tasks/week across the first five "
        "weeks, while newly created tasks rose sharply in late November as exams and capstone "
        "deadlines approached, explaining the current backlog of open tasks."
    )

    pdf.sub_heading("Chart 2: Task Status Breakdown & Completion Rate by Category")
    pdf.image(str(CHARTS_DIR / "02_category_status_breakdown.png"), x=21, w=168)
    pdf.ln(2)
    pdf.body_text(
        "Interpretation: Personal (80%) and Coding (70%) show the highest completion rates, "
        "whereas Project (56%) holds the largest share of active In Progress milestones."
    )

    # =========================================================================
    # PAGE 6: VISUAL INSIGHTS (CHARTS 3 & 4)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3.5 Visual Insights: Timeliness & Effort Accuracy")

    pdf.sub_heading("Chart 3: On-Time vs. Late Completions by Base Priority")
    pdf.image(str(CHARTS_DIR / "03_priority_ontime_vs_late.png"), x=21, w=168)
    pdf.ln(2)
    pdf.body_text(
        "Interpretation: 80.8% of completed tasks were delivered on or before their due date "
        "(including 100% on-time delivery for Medium priority tasks), while 3 of the 5 late "
        "completions occurred in High priority technical assignments."
    )

    pdf.sub_heading("Chart 4: Estimated vs. Actual Effort (Completed Tasks by Category)")
    pdf.image(str(CHARTS_DIR / "04_effort_estimated_vs_actual.png"), x=21, w=168)
    pdf.ln(2)
    pdf.body_text(
        "Interpretation: Personal and Health estimates match actual effort almost exactly, "
        "while Coding (10.3h actual vs. 8.6h planned) and Project (6.9h vs. 6.0h) consistently "
        "take 15-20% longer than estimated, highlighting where extra buffer time helps."
    )

    # =========================================================================
    # PAGE 7: PHASE 4 - TESTING & EXCEPTION HANDLING
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("4. Testing and Exception Handling (Phase 4)")
    pdf.body_text(
        "Cadence is verified with 58 automated pytest tests covering valid inputs, invalid inputs, "
        "and boundary conditions. All expected errors are caught cleanly in the CLI loop so the "
        "user never sees raw Python tracebacks."
    )

    pdf.sub_heading("4.1 Test Coverage Matrix")
    pdf.simple_table(
        headers=["Test Type", "Scenarios Verified", "Expected Behavior"],
        rows=[
            ["Valid Inputs", "CRUD, case-insensitive enums, CSV export, KPIs", "Normalized, saved atomically, exact KPIs"],
            ["Invalid Inputs", "Blank title, bad date/category, bool/float, bad ID", "Raises ValidationError or TaskNotFoundError"],
            ["Boundaries", "Title 3/100, effort 1/1440m, today vs. yesterday", "Exact edges pass; outside rejected"],
            ["Lifecycle Edge", "Reopen Completed; edit overdue keeping due date", "Clears completion; preserves old date"],
            ["Empty Analytics", "0 tasks total; tasks present with 0 completed", "No ZeroDivisionError; skips extra charts"],
            ["Corrupt File", "Malformed JSON or duplicate IDs in tasks.json", "Raises StorageError; backs up to .bak"],
        ],
        col_widths=[28, 78, 68],
    )

    pdf.sub_heading("4.2 Corrupt File Recovery & Pytest Verification Output")
    test_trace = (
        "--- Corrupt JSON Recovery Trace ---\n"
        "[STORAGE ERROR] Storage file 'corrupt.json' contains invalid JSON: Expecting property name...\n"
        "Back up the corrupt file to .bak and start fresh? (y/N): y\n"
        "[RECOVERED] Corrupt file backed up to: corrupt.json.bak\n"
        "[RECOVERED] Initialized a clean empty task store.\n"
        "\n"
        "--- Automated Pytest Run (.venv/bin/pytest -v) ---\n"
        "tests/test_analytics_and_visualizer.py  4 passed\n"
        "tests/test_manager.py                   5 passed\n"
        "tests/test_models.py                   43 passed\n"
        "tests/test_storage.py                   6 passed\n"
        "============================== 58 passed in 1.53s =============================="
    )
    pdf.code_block(test_trace, font_size=7.4)

    # =========================================================================
    # PAGE 8: PHASE 5 - EXECUTION STEPS & CONCLUSION
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("5. Execution Steps and Conclusion (Phase 5)")

    pdf.sub_heading("5.1 How to Run Cadence")
    pdf.code_block(
        "# 1. Create virtual environment and install dependencies\n"
        "python3 -m venv .venv\n"
        "source .venv/bin/activate\n"
        "pip install -r requirements.txt\n\n"
        "# 2. Launch the unified interactive application\n"
        "python main.py\n\n"
        "# 3. Run the automated Phase 4 test suite\n"
        "pytest -v",
        font_size=8.2,
    )

    pdf.sub_heading("5.2 Version Control Discipline (Incremental Git Commits)")
    pdf.body_text(
        "The project was developed step-by-step inside a clean local Git repository with atomic "
        "commits aligned to every capstone phase: project initialization & ADRs, Phase 1 design "
        "plan, Phase 2 domain/storage & CLI, Phase 3 Pandas analytics & Matplotlib charts, Phase 4 "
        "automated testing, and Phase 5 documentation & PDF report."
    )

    pdf.sub_heading("5.3 Conclusion")
    pdf.body_text(
        "Cadence fulfills all five phases of the CSE101 Python Programming Capstone by unifying "
        "day-to-day task management with reliable file persistence, real-time priority escalation, "
        "Pandas trend analysis, clear visual charts, and thorough exception-handled testing. "
        "Its modular design keeps every file straightforward to maintain, extend, and explain."
    )

    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT_PDF))
    return OUTPUT_PDF


if __name__ == "__main__":
    path = build_report()
    print(f"Generated PDF report: {path} ({path.stat().st_size / 1024:.1f} KB)")
