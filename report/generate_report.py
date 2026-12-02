"""Generate a clean, authentic 100-mark Capstone PDF report for Cadence."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.fonts import FontFace
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cadence.analytics import analyze_productivity  # noqa: E402
from cadence.storage import JsonTaskStorage  # noqa: E402
from cadence.visualizer import generate_all_charts  # noqa: E402

SAMPLE_FILE = ROOT_DIR / "data" / "sample_tasks.json"
CHARTS_DIR = ROOT_DIR / "outputs" / "charts"
SCREENSHOTS_DIR = ROOT_DIR / "outputs" / "screenshots"
OUTPUT_PDF = ROOT_DIR / "report" / "Cadence_Capstone_Report.pdf"

# Understated, authentic academic monochrome palette (RGB)
INK = (24, 28, 34)
BODY = (46, 52, 60)
MUTED = (102, 110, 120)
RULE = (205, 210, 218)
HEADER_BG = (238, 241, 245)
ZEBRA_BG = (250, 251, 252)
BOX_BG = (246, 247, 249)
ACCENT_LINE = (75, 85, 99)


class CapstoneReportPDF(FPDF):
    """Authentic, minimal academic PDF layout with auto-wrapping tables and crisp figures."""

    def __init__(self) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_margins(18, 17, 18)
        self.set_auto_page_break(auto=True, margin=17)
        self.alias_nb_pages()

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "", 8.2)
        self.set_text_color(*MUTED)
        self.cell(
            0,
            5.5,
            "Cadence - CSE101 Python Programming Capstone Report",
            align="L",
        )
        self.ln(6.2)
        self.set_draw_color(*RULE)
        self.set_line_width(0.25)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(3.5)

    def footer(self) -> None:
        if self.page_no() == 1:
            return
        self.set_y(-12.5)
        self.set_font("Helvetica", "", 8.2)
        self.set_text_color(*MUTED)
        self.cell(
            0,
            5.5,
            f"Sagar Banik (Roll No: 2601060038)  |  BCA (AI & DS) Sem 1, KRMU  |  Page {self.page_no()} of {{nb}}",
            align="C",
        )

    def section_heading(self, title: str) -> None:
        self.ln(1)
        self.set_font("Helvetica", "B", 12.6)
        self.set_text_color(*INK)
        self.cell(0, 7.2, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*RULE)
        self.set_line_width(0.25)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(3.5)

    def sub_heading(self, title: str) -> None:
        self.ln(1.4)
        self.set_font("Helvetica", "B", 10.0)
        self.set_text_color(*INK)
        self.cell(0, 5.8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(0.7)

    def body_text(self, text: str) -> None:
        self.set_font("Helvetica", "", 9.3)
        self.set_text_color(*BODY)
        self.multi_cell(0, 4.9, text, align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(1.6)

    def bullet(self, lead: str, text: str = "") -> None:
        self.set_x(21)
        self.set_text_color(*BODY)
        if text:
            self.set_font("Helvetica", "B", 9.0)
            self.write(4.7, f"- {lead}: ")
            self.set_font("Helvetica", "", 9.0)
            self.multi_cell(0, 4.7, text, align="L", new_x="LMARGIN", new_y="NEXT")
        else:
            self.set_font("Helvetica", "", 9.0)
            self.multi_cell(171, 4.7, f"- {lead}", align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(0.6)

    def callout_box(self, title: str, text: str) -> None:
        """Draw a quiet, understated light-gray note box with a thin slate left accent."""
        y_start = self.get_y()
        self.set_x(18)
        self.set_fill_color(*BOX_BG)
        self.set_draw_color(*RULE)
        self.set_line_width(0.2)

        self.set_font("Helvetica", "B", 8.9)
        self.set_text_color(*INK)
        self.multi_cell(
            174,
            5.2,
            f"  {title}",
            border="LTR",
            fill=True,
            align="L",
            new_x="LMARGIN",
            new_y="NEXT",
        )
        self.set_x(18)
        self.set_font("Helvetica", "", 8.7)
        self.set_text_color(*BODY)
        self.multi_cell(
            174,
            4.6,
            f"  {text}",
            border="LBR",
            fill=True,
            align="L",
            new_x="LMARGIN",
            new_y="NEXT",
        )
        y_end = self.get_y()

        # Crisp thin left accent stripe
        self.set_fill_color(*ACCENT_LINE)
        self.rect(18, y_start, 0.85, y_end - y_start, style="F")
        self.set_fill_color(255, 255, 255)
        self.ln(2.2)

    def code_block(self, text: str, font_size: float = 7.2) -> None:
        self.set_x(18)
        self.set_fill_color(*BOX_BG)
        self.set_draw_color(*RULE)
        self.set_line_width(0.25)
        self.set_font("Courier", "", font_size)
        self.set_text_color(32, 36, 42)
        self.multi_cell(
            174,
            3.7,
            text,
            border=1,
            fill=True,
            align="L",
            new_x="LMARGIN",
            new_y="NEXT",
        )
        self.set_fill_color(255, 255, 255)
        self.ln(2.2)

    def screenshot_figure(self, image_path: Path, caption: str, width: float = 164.0) -> None:
        """Render a centered, subtly framed real screenshot with a clean figure caption."""
        with Image.open(image_path) as im:
            img_w, img_h = im.size
        height = width * (img_h / img_w)
        x = (210.0 - width) / 2.0
        y = self.get_y()

        self.image(str(image_path), x=x, y=y, w=width, h=height)
        self.set_draw_color(*RULE)
        self.set_line_width(0.3)
        self.rect(x, y, width, height, style="D")
        self.set_y(y + height + 1.8)

        self.set_font("Helvetica", "I", 8.3)
        self.set_text_color(*MUTED)
        self.multi_cell(0, 4.2, caption, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2.8)

    def auto_table(
        self,
        headers: list[str],
        rows: list[list[str]],
        col_widths: tuple[float, ...],
        font_size: float = 8.4,
        compact: bool = False,
    ) -> None:
        """Render an understated academic table with light-gray headers and auto-wrapping cells."""
        self.set_x(18)
        self.set_fill_color(255, 255, 255)
        self.set_font("Helvetica", "", font_size)
        self.set_text_color(*BODY)
        self.set_draw_color(*RULE)
        self.set_line_width(0.2)

        heading_style = FontFace(
            emphasis="BOLD",
            color=INK,
            fill_color=HEADER_BG,
        )
        line_h = 3.9 if compact else 4.4
        pad = (1.0, 1.6, 1.0, 1.6) if compact else (1.4, 2.0, 1.4, 2.0)

        with self.table(
            col_widths=col_widths,
            headings_style=heading_style,
            cell_fill_color=ZEBRA_BG,
            cell_fill_mode="ROWS",
            line_height=line_h,
            padding=pad,
            text_align="LEFT",
            borders_layout="ALL",
        ) as table:
            header_row = table.row()
            for item in headers:
                header_row.cell(item)
            for row_data in rows:
                row = table.row()
                for cell_val in row_data:
                    row.cell(cell_val)
        self.set_fill_color(255, 255, 255)
        self.ln(2.0 if compact else 2.5)


def build_report() -> Path:
    """Build the authentic, minimal 13-page 100-mark Capstone PDF report."""
    tasks, _ = JsonTaskStorage(SAMPLE_FILE).load()
    summary = analyze_productivity(tasks, today=date(2026, 12, 2))
    generate_all_charts(summary, CHARTS_DIR)

    completed_sample_json = json.dumps(tasks[0].to_dict(), indent=2)
    overdue_sample_json = json.dumps(tasks[26].to_dict(), indent=2)

    pdf = CapstoneReportPDF()

    # =========================================================================
    # PAGE 1: AUTHENTIC, SIMPLE ACADEMIC COVER PAGE
    # =========================================================================
    pdf.add_page()
    pdf.ln(14)

    # University Identity (Centered, timeless academic style)
    pdf.set_font("Helvetica", "B", 14.5)
    pdf.set_text_color(*INK)
    pdf.cell(0, 7.5, "K.R. MANGALAM UNIVERSITY", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10.0)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 5.5, "Gurugram, Haryana", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5.5, "School of Engineering and Technology", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_draw_color(*RULE)
    pdf.set_line_width(0.3)
    pdf.line(78, pdf.get_y(), 132, pdf.get_y())
    pdf.ln(10)

    # Report Type & Course Label
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 5.5, "PYTHON PROGRAMMING CAPSTONE PROJECT REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(
        0,
        5.5,
        "Programming for Problem Solving Using Python (CSE101, Sec-C)",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.ln(12)

    # Project Title & Centered Subtitle (no stretched justification)
    pdf.set_font("Helvetica", "B", 26.0)
    pdf.set_text_color(*INK)
    pdf.cell(0, 12.0, "Cadence", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 11.5)
    pdf.set_text_color(*BODY)
    pdf.set_x(28)
    pdf.multi_cell(
        154,
        6.2,
        "An Integrated Python Productivity Management, Analytics, and Visual Insights System",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.ln(14)
    pdf.set_draw_color(*RULE)
    pdf.set_line_width(0.3)
    pdf.line(35, pdf.get_y(), 175, pdf.get_y())
    pdf.ln(12)

    # Classic Two-Column Academic Submission Block
    y_cols = pdf.get_y()
    left_x = 26
    right_x = 114

    pdf.set_xy(left_x, y_cols)
    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_text_color(*MUTED)
    pdf.cell(78, 5.5, "SUBMITTED BY", new_x="LEFT", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 11.0)
    pdf.set_text_color(*INK)
    pdf.cell(78, 6.5, "Sagar Banik", new_x="LEFT", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.4)
    pdf.set_text_color(*BODY)
    pdf.cell(78, 5.4, "Roll No: 2601060038", new_x="LEFT", new_y="NEXT")
    pdf.cell(78, 5.4, "BCA (AI & DS) - Semester 1", new_x="LEFT", new_y="NEXT")
    pdf.cell(78, 5.4, "Section C", new_x="LEFT", new_y="NEXT")

    pdf.set_xy(right_x, y_cols)
    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_text_color(*MUTED)
    pdf.cell(78, 5.5, "SUBMITTED TO", new_x="LEFT", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*INK)
    pdf.cell(78, 6.2, "Vibha Kushwaha", new_x="LEFT", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.0)
    pdf.set_text_color(*MUTED)
    pdf.cell(78, 4.8, "Course Instructor", new_x="LEFT", new_y="NEXT")
    pdf.ln(1.8)
    pdf.set_x(right_x)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(*INK)
    pdf.cell(78, 6.0, "Lucky Verma", new_x="LEFT", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.0)
    pdf.set_text_color(*MUTED)
    pdf.cell(78, 4.8, "Lab Coordinator", new_x="LEFT", new_y="NEXT")

    pdf.set_y(y_cols + 46)
    pdf.set_draw_color(*RULE)
    pdf.set_line_width(0.3)
    pdf.line(35, pdf.get_y(), 175, pdf.get_y())
    pdf.ln(10)

    # Compact Tech & Session Line
    pdf.set_font("Helvetica", "", 9.0)
    pdf.set_text_color(*MUTED)
    pdf.cell(
        0,
        5.5,
        "Technology Stack: Python 3.12  |  Pandas  |  Matplotlib  |  JSON & CSV  |  Pytest  |  Git",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(16)

    # Understated Declaration Block
    pdf.callout_box(
        "Declaration of Originality",
        "I, Sagar Banik (Roll No: 2601060038), declare that the capstone project 'Cadence' "
        "submitted for CSE101 (Programming for Problem Solving Using Python) is my own original "
        "work, built step-by-step across all five phases with regular Git commits, automated "
        "tests, and verified terminal screenshots.",
    )

    pdf.set_y(-28)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 5.5, "Academic Session 2026 - 2027  |  December 2026", align="C")

    # =========================================================================
    # PAGE 2: TABLE OF CONTENTS, EXECUTIVE SUMMARY & KEY TERMS EXPLAINED
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("Table of Contents & Rubric Mapping (100 Marks)")

    pdf.auto_table(
        headers=["Section", "Capstone Phase & Topic", "Marks", "Pages"],
        rows=[
            ["Overview", "Executive Summary & Key Terms Explained Simply", "-", "Page 2"],
            ["Section 1", "Phase 1: Task Management Design & Planning (Schema, Categories, Rules)", "20", "Pages 3 - 4"],
            ["Section 2", "Phase 2: Implementation, File Storage, Sample Data & Live Screenshots", "20", "Pages 5 - 7"],
            ["Section 3", "Phase 3: Productivity Analysis (Pandas) & Visual Charts (Matplotlib)", "20", "Pages 8 - 10"],
            ["Section 4", "Phase 4: Testing (Valid/Invalid/Boundary) & Exception Handling", "20", "Pages 11 - 12"],
            ["Section 5", "Phase 5: Execution Guide, Git History, Reflections & Conclusion", "20", "Page 13"],
        ],
        col_widths=(24, 108, 18, 24),
        font_size=8.4,
    )

    pdf.sub_heading("Executive Summary")
    pdf.body_text(
        "Students juggle lectures, coding labs, projects, and personal routines every week, yet basic "
        "to-do lists only show checkboxes. They do not warn you when a deadline is getting close, and "
        "they cannot show whether your study habits are improving over time. Cadence solves this in "
        "one unified Python application: you manage tasks through a simple numbered menu, your records "
        "are saved safely in a JSON file (with one-click CSV export), Pandas analyzes your completion "
        "trends and time-planning accuracy, and Matplotlib generates four clear charts."
    )

    pdf.sub_heading("Key Terms Explained in Simple Words")
    pdf.auto_table(
        headers=["Term", "Simple Meaning (Plain English)"],
        rows=[
            ["Task", "One piece of work you want to track (for example: 'Solve Python Loops Lab')."],
            ["Category", "One of 5 fixed life areas (Academic, Coding, Project, Personal, Health) that groups similar tasks."],
            ["Base Priority", "The importance level you originally pick for a task: Low, Medium, High, or Critical."],
            ["Effective Priority", "The live urgency level Cadence calculates automatically as a deadline gets closer or passes."],
            ["Overdue", "An unfinished task whose due date has already passed (calculated live from today's date)."],
            ["JSON File", "A clean, structured text format for storing data (keeps numbers as numbers and empty fields as null)."],
            ["Atomic Save", "Saving to a temporary file first and swapping it in one step so crashes never break your data."],
            ["Pandas DataFrame", "A smart, spreadsheet-like table inside Python used to group, count, and summarize records fast."],
            ["Exception Handling", "Using try/except blocks to catch mistakes (like typing a bad date) without crashing the program."],
            ["Boundary Testing", "Testing the exact edges of allowed rules (like a 3-letter title, 1-minute effort, or 0 tasks)."],
        ],
        col_widths=(38, 136),
        font_size=8.2,
    )

    # =========================================================================
    # PAGE 3: PHASE 1 - DESIGN & PLANNING (PART A)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("1. Task Management Design & Planning (Phase 1 - 20 Marks)")

    pdf.sub_heading("1.1 Problem Background")
    pdf.body_text(
        "When semester workloads grow, keeping tasks in scattered notes or phone reminders causes "
        "three common problems: (1) deadlines sneak up without warning, (2) tasks consistently take "
        "longer than expected because actual time is never tracked, and (3) there is no clear visual "
        "feedback showing which subjects or areas are falling behind."
    )

    pdf.sub_heading("1.2 Project Objectives")
    pdf.bullet("Unified Application", "Run everything -- task tracking, storage, analytics, and charts -- from one entry point (main.py).")
    pdf.bullet("Smart Prioritization", "Automatically boost urgency for tasks due within 2 days or already overdue.")
    pdf.bullet("Reliable Storage", "Persist every change immediately in JSON with crash-safe saves and easy CSV export.")
    pdf.bullet("Actionable Insights", "Use Pandas and Matplotlib to turn raw task logs into clear KPIs and visual trends.")
    pdf.bullet("Crash-Free Usability", "Validate all inputs and handle every error politely with zero raw Python tracebacks.")

    pdf.sub_heading("1.3 Complete Task Data Schema (11 Stored Fields)")
    pdf.auto_table(
        headers=["Field Name", "Data Type", "Allowed Values / Rule", "Why We Store It"],
        rows=[
            ["id", "int", "1, 2, 3... (never reused)", "Uniquely identifies each task for quick updates/deletes"],
            ["title", "str", "3 to 100 non-blank chars", "Short, clear name of what needs to be done"],
            ["description", "str", "0 to 300 chars (optional)", "Extra notes, lab details, or instructions"],
            ["category", "str", "5 fixed canonical names", "Groups tasks cleanly for category-wise charts"],
            ["base_priority", "str", "Low, Medium, High, Critical", "Saves the user's original priority choice safely"],
            ["due_date", "str", "YYYY-MM-DD (>= today on add)", "Target deadline used for overdue & timeliness checks"],
            ["status", "str", "Pending, In Progress, Completed", "Tracks where the task currently stands"],
            ["estimated_minutes", "int", "1 to 1440 (up to 24 hrs)", "Planned time needed before starting the task"],
            ["created_at", "str", "YYYY-MM-DD (auto-filled)", "Tracks weekly task creation trends over time"],
            ["completed_at", "str | null", "YYYY-MM-DD or null if open", "Measures weekly completions and on-time delivery"],
            ["actual_minutes", "int | null", "1 to 1440 or null if open", "Compares real effort against planned estimate"],
        ],
        col_widths=(32, 20, 48, 74),
        font_size=8.0,
    )

    pdf.callout_box(
        "Why 3 Extra Fields Are Calculated Live (Not Stored on Disk)",
        "Overdue status, Effective Priority, and On-Time vs. Late Completion are computed live from "
        "due_date and today's date whenever you view or analyze tasks. If Overdue were saved inside "
        "the file, a task due yesterday would still look 'Pending' until manually edited. Computing "
        "them live guarantees the app is always accurate the moment you open it.",
    )

    # =========================================================================
    # PAGE 4: PHASE 1 - DESIGN & PLANNING (PART B)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("1. Design & Planning Continued: Categories, Rules & Flow")

    pdf.sub_heading("1.4 Category Logic (5 Canonical Domains)")
    pdf.body_text(
        "If users could type any free-text category, small typos like 'coding', 'Coding ', and 'Code' "
        "would split into three separate bars on charts. Cadence solves this by allowing 5 fixed "
        "categories and matching input case-insensitively (typing 'coding' automatically saves 'Coding')."
    )
    pdf.auto_table(
        headers=["Category", "What Belongs Here", "BCA AI & DS Semester 1 Examples"],
        rows=[
            ["Academic", "Lectures, notes, worksheets, exam prep", "Linear Algebra worksheet, Statistics assignment"],
            ["Coding", "Programming labs, practice, debugging", "Python loops lab, Pandas groupby practice"],
            ["Project", "Capstone milestones, Git, reports", "Design task schema, build PDF report"],
            ["Personal", "Daily admin, organization, errands", "Organize study folders, plan revision timetable"],
            ["Health", "Fitness, sleep, hydration, checkups", "Morning brisk walk, 8-hour sleep routine"],
        ],
        col_widths=(26, 68, 80),
        font_size=8.2,
    )

    pdf.sub_heading("1.5 Priority Escalation Rules (Base Priority -> Effective Priority)")
    pdf.body_text(
        "For completed tasks, priority never changes. For open tasks, Cadence checks how many days "
        "remain (days_left = due_date - today) and automatically boosts urgent items to the top of "
        "your list while preserving your original Base Priority in storage:"
    )
    pdf.auto_table(
        headers=["Deadline Window", "Escalation Rule", "Example Display"],
        rows=[
            ["Upcoming (more than 2 days left)", "No change; keep Base Priority", "Low -> Low"],
            ["Due Soon (0 to 2 days left)", "Boost by +1 level (capped at Critical)", "Medium -> High"],
            ["Overdue (past due date)", "Immediately boost to Critical + [OVERDUE]", "Low -> Critical"],
            ["Completed Task", "No escalation; moves below open tasks", "Medium -> Medium"],
        ],
        col_widths=(58, 72, 44),
        font_size=8.2,
    )
    pdf.body_text(
        "Sorting Order: Open tasks always appear before Completed tasks, ordered by: "
        "(1) Highest Effective Priority -> (2) Earliest Due Date -> (3) Lowest Task ID."
    )

    pdf.sub_heading("1.6 Status Lifecycle & Edge-Case Rules")
    pdf.bullet("Completing a Task", "Sets status = 'Completed', records today as completed_at, and saves actual_minutes (pressing Enter defaults to estimated_minutes for speed).")
    pdf.bullet("Reopening a Task", "Changing a Completed task back to Pending or In Progress automatically clears completed_at and actual_minutes back to null so analytics stay honest.")
    pdf.bullet("Editing an Overdue Task", "Pressing Enter keeps an existing past due date intact, while typing a brand-new past date on an open task is rejected.")
    pdf.bullet("Deleting a Task", "Asks for (y/N) confirmation and removes the task permanently without reusing its ID.")

    pdf.sub_heading("1.7 System Architecture Flow")
    arch_diagram = (
        "  [ main.py ]  (Single Unified Application Entry Point)\n"
        "       |\n"
        "       v\n"
        "  [ cadence/cli.py ]  (Interactive Menu 1-8 + Formatted Tables + Error Catching)\n"
        "       |---> [ cadence/manager.py ]  (Add, View, Update, Complete, Delete, Search)\n"
        "       |        |---> [ cadence/models.py ]   (Validation, Effective Priority, Overdue)\n"
        "       |        +---> [ cadence/storage.py ]  (Atomic JSON Save, .bak Recovery, CSV Export)\n"
        "       |\n"
        "       +---> [ cadence/analytics.py ]   (Pandas DataFrame KPIs & Automated Insights)\n"
        "                +---> [ cadence/visualizer.py ]  (4 High-DPI Labelled Matplotlib Charts)"
    )
    pdf.code_block(arch_diagram, font_size=7.0)

    # =========================================================================
    # PAGE 5: PHASE 2 - IMPLEMENTATION & STORAGE (PART A)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("2. Task Implementation & File Storage (Phase 2 - 20 Marks)")

    pdf.sub_heading("2.1 Modular Code Design (Why Splitting Files Helps)")
    pdf.body_text(
        "Instead of dumping 1,000 lines into one hard-to-read script, Cadence separates each job into "
        "its own small Python module inside the cadence/ package. Every file has one clear purpose, "
        "making it easy to test, maintain, and explain during a viva:"
    )
    pdf.auto_table(
        headers=["File Path", "Role in Plain English"],
        rows=[
            ["main.py", "Starts the whole app from one command; accepts optional --data-file path."],
            ["cadence/exceptions.py", "Defines 4 clear error types so every failure shows a helpful message."],
            ["cadence/models.py", "Defines the Task structure, input checks, and deadline priority rules."],
            ["cadence/storage.py", "Reads/writes data/tasks.json safely, backs up corrupt files, exports CSV."],
            ["cadence/manager.py", "Handles all task actions (add, list, update, complete, reopen, delete, search)."],
            ["cadence/cli.py", "Displays the numbered menu, ASCII tables, and prompts; catches all errors."],
            ["cadence/analytics.py", "Uses Pandas to calculate completion rates, effort accuracy, and insights."],
            ["cadence/visualizer.py", "Uses Matplotlib to draw and save 4 labelled charts as PNG images."],
        ],
        col_widths=(44, 130),
        font_size=7.9,
        compact=True,
    )

    pdf.sub_heading("2.2 Storage Choice: Why JSON Primary + Optional CSV Export?")
    pdf.auto_table(
        headers=["Feature", "JSON Primary (Chosen)", "CSV Primary (Alternative)"],
        rows=[
            ["Data Types", "Keeps ints as ints and empty values as null", "Everything loads back as plain text strings"],
            ["ID Counter", "Stores next_id right alongside tasks in 1 file", "Needs a separate file to prevent ID reuse"],
            ["Commas in Notes", "Handled natively without escaping issues", "Requires careful quoting for commas/newlines"],
            ["Excel Viewing", "Solved via built-in 1-click CSV export option", "Opens directly in Excel without export"],
        ],
        col_widths=(32, 72, 70),
        font_size=7.9,
        compact=True,
    )

    pdf.sub_heading("2.3 How Atomic Saving Protects Against Data Corruption")
    pdf.body_text(
        "If a program writes directly over tasks.json and your laptop loses power halfway through, the "
        "file becomes half-written and unreadable. Cadence avoids this with a 3-step atomic save: "
        "(1) write the full JSON to a temporary file in data/, (2) flush it to disk with os.fsync(), "
        "and (3) swap it into data/tasks.json in one instant step using os.replace()."
    )

    pdf.sub_heading("2.4 Unified Menu Flow (Options 1 to 8 + 0)")
    pdf.auto_table(
        headers=["Option", "Feature", "What the User Can Do"],
        rows=[
            ["1", "Add Task", "Create a new validated task (title, notes, category, priority, due date, effort)."],
            ["2", "View Tasks", "See all tasks sorted by urgency, or filter by Status, Category, Priority, or Overdue."],
            ["3", "Update Task", "Edit any field (press Enter to keep existing value); supports reopening completed tasks."],
            ["4", "Mark Completed", "Fast 1-step shortcut to finish a task and log actual minutes spent."],
            ["5", "Delete Task", "Preview the task and permanently remove it after (y/N) confirmation."],
            ["6", "Search Tasks", "Case-insensitive keyword search across titles and descriptions + optional filters."],
            ["7", "Analytics & Charts", "Run Pandas KPI summary, view insights, and generate all 4 PNG charts."],
            ["8", "Data Tools", "Export tasks to CSV, reload the 40-task sample dataset, or clear all tasks."],
            ["0", "Exit", "Close Cadence safely (Ctrl+C is also handled politely anywhere)."],
        ],
        col_widths=(16, 36, 122),
        font_size=7.8,
        compact=True,
    )

    # =========================================================================
    # PAGE 6: PHASE 2 - SAMPLE DATA & EXPLAINED CODE HIGHLIGHTS
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("2. Implementation Continued: Sample Data & Code Highlights")

    pdf.sub_heading("2.5 Realistic 40-Task Sample Dataset (data/sample_tasks.json)")
    pdf.body_text(
        "To demonstrate realistic productivity trends on first run, Cadence ships with 40 hand-crafted "
        "tasks modeled on a BCA (AI & DS) Semester 1 student across 6 weeks (2026-10-20 to 2026-12-15): "
        "26 Completed (21 On-Time, 5 Late), 4 Overdue open tasks, 4 Due-Soon open tasks (0-2 days left), "
        "and 6 Upcoming open tasks across all 5 categories and 4 priority levels."
    )

    pdf.sub_heading("Example 1: Completed Task Record (with completed_at & actual_minutes)")
    pdf.code_block(completed_sample_json, font_size=7.0)

    pdf.sub_heading("Example 2: Open Overdue Task Record (completion fields cleanly null)")
    pdf.code_block(overdue_sample_json, font_size=7.0)

    pdf.sub_heading("2.6 Easy-to-Explain Core Python Code Highlights")
    priority_code = (
        "def effective_priority(self, today: date | None = None) -> str:\n"
        "    if self.status == 'Completed':\n"
        "        return self.base_priority             # Completed tasks never escalate\n"
        "    days_left = self.days_until_due(today)\n"
        "    if days_left < 0:\n"
        "        return 'Critical'                     # Overdue -> immediate Critical\n"
        "    if 0 <= days_left <= 2:\n"
        "        idx = PRIORITIES.index(self.base_priority)\n"
        "        return PRIORITIES[min(idx + 1, 3)]    # Due within 2 days -> +1 tier\n"
        "    return self.base_priority"
    )
    pdf.code_block(priority_code, font_size=7.1)
    pdf.body_text(
        "How it works: This short method computes Effective Priority without changing base_priority "
        "on disk. Passing an optional 'today' date also makes it 100% deterministic to unit-test."
    )

    # =========================================================================
    # PAGE 7: PHASE 2 - REAL LIVE TERMINAL SCREENSHOTS
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("2.7 Live Application Screenshots (Real Terminal Output)")
    pdf.body_text(
        "The screenshots below were captured directly from running Cadence in the terminal, showing "
        "the unified menu, Overdue filtering with automatic priority escalation, keyword search, "
        "invalid input rejection, and valid task creation."
    )

    pdf.screenshot_figure(
        SCREENSHOTS_DIR / "01_cli_menu_and_overdue.png",
        "Figure 1: Live Cadence Main Menu and Overdue Filter (Option 2 -> Filter 4) displaying Effective Priority escalation.",
        width=162.0,
    )
    pdf.screenshot_figure(
        SCREENSHOTS_DIR / "02_cli_search_and_crud.png",
        "Figure 2: Live Keyword Search ('Pandas'), invalid short-title rejection ([ERROR]), and valid Task #41 creation ([OK]).",
        width=162.0,
    )

    # =========================================================================
    # PAGE 8: PHASE 3 - PRODUCTIVITY ANALYSIS (PANDAS KPIs & TABLES)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3. Productivity Analysis & Visualization (Phase 3 - 20 Marks)")

    pdf.sub_heading("3.1 How Pandas Analyzes Productivity")
    pdf.body_text(
        "cadence/analytics.py loads all validated tasks into a Pandas DataFrame (a structured table "
        "in memory), converts date strings with pd.to_datetime(), groups dates into ISO weeks with "
        ".dt.to_period('W-SUN'), extracts weekday names with .dt.day_name(), and aggregates counts "
        "and effort hours by Category and Base Priority."
    )

    sc = summary["status_counts"]
    pdf.sub_heading("3.2 Overall Productivity KPI Summary (40-Task Sample Dataset)")
    pdf.auto_table(
        headers=["Metric", "Simple Formula / Meaning", "Measured Result"],
        rows=[
            ["Completion Rate", "Completed Tasks / Total Tasks x 100", f"{summary['completion_rate']:.1f}% ({sc['Completed']}/{summary['total_tasks']})"],
            ["On-Time Delivery Rate", "Finished on or before due_date / Completed", f"{summary['on_time_rate']:.1f}% ({summary['on_time_count']} On-Time, {summary['late_count']} Late)"],
            ["Overdue Open Tasks", "Incomplete tasks where due_date < today", f"{summary['overdue_count']} open tasks"],
            ["Total Logged Effort", "Sum of actual_minutes / 60 (Completed)", f"{summary['total_actual_hours']:.2f} hrs (Planned: {summary['total_estimated_hours']:.2f} hrs)"],
            ["Estimation Accuracy", "How close actual time is to planned time", f"{summary['estimation_accuracy_pct']:.1f}% (Ratio: {summary['effort_ratio']:.2f}x)"],
            ["Peak Productivity Day", "Weekday with highest completed task count", str(summary["peak_productivity_day"])],
        ],
        col_widths=(42, 74, 58),
        font_size=8.1,
    )

    pdf.sub_heading("3.3 Category-Wise & Priority-Wise Breakdowns")
    cat_rows = [
        [
            str(r["category"]),
            str(int(r["total"])),
            str(int(r["completed"])),
            str(int(r["in_progress"])),
            str(int(r["pending"])),
            f"{r['completion_rate']:.1f}%",
            f"{r['estimated_hours']:.2f}h",
            f"{r['actual_hours']:.2f}h",
        ]
        for _, r in summary["category_summary"].iterrows()
    ]
    pdf.auto_table(
        headers=["Category", "Total", "Done", "In Prog", "Pending", "Rate", "Est (h)", "Act (h)"],
        rows=cat_rows,
        col_widths=(30, 18, 18, 22, 22, 20, 22, 22),
        font_size=8.1,
    )

    prio_rows = [
        [
            str(r["base_priority"]),
            str(int(r["total"])),
            str(int(r["completed"])),
            str(int(r["on_time"])),
            str(int(r["late"])),
            f"{r['on_time_rate']:.1f}%",
        ]
        for _, r in summary["priority_summary"].iterrows()
    ]
    pdf.auto_table(
        headers=["Base Priority", "Total Tasks", "Completed", "On-Time", "Late", "On-Time Rate"],
        rows=prio_rows,
        col_widths=(36, 26, 26, 26, 26, 34),
        font_size=8.1,
    )

    pdf.sub_heading("3.4 Automated Plain-English Insights Generated by Cadence")
    for idx, insight in enumerate(summary["insights"], start=1):
        pdf.bullet(f"Insight {idx}", insight)

    # =========================================================================
    # PAGE 9: PHASE 3 - VISUAL INSIGHTS (CHARTS 1 & 2)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3.5 Visual Insights: Weekly Trends & Category Balance")

    pdf.sub_heading("Figure 3 (Chart 1): Weekly Task Creation vs. Completion Trend")
    pdf.image(str(CHARTS_DIR / "01_weekly_completion_trend.png"), x=30, w=150)
    pdf.ln(1.2)
    pdf.bullet("What it shows", "Compares how many tasks were added each week (navy) against how many were finished (teal).")
    pdf.bullet("Key finding", "Completions stayed steady at 4 tasks/week for five weeks, while new tasks surged to 8-9/week in late November.")
    pdf.bullet("Practical takeaway", "The late-semester surge explains the open backlog; capping new non-essential tasks helps clear overdue work.")

    pdf.ln(0.5)
    pdf.sub_heading("Figure 4 (Chart 2): Task Status Breakdown & Completion Rate by Category")
    pdf.image(str(CHARTS_DIR / "02_category_status_breakdown.png"), x=30, w=150)
    pdf.ln(1.2)
    pdf.bullet("What it shows", "Stacked counts of Completed, In Progress, and Pending tasks per Category, labelled with completion %.")
    pdf.bullet("Key finding", "Personal (80%) and Coding (70%) lead in completion, while Project (56%) holds the most active In Progress work.")
    pdf.bullet("Practical takeaway", "Academic and Project categories carry the highest unfinished load and deserve top focus before exams.")

    # =========================================================================
    # PAGE 10: PHASE 3 - VISUAL INSIGHTS (CHARTS 3 & 4)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("3.6 Visual Insights: Deadline Timeliness & Effort Accuracy")

    pdf.sub_heading("Figure 5 (Chart 3): On-Time vs. Late Completions by Base Priority")
    pdf.image(str(CHARTS_DIR / "03_priority_ontime_vs_late.png"), x=30, w=150)
    pdf.ln(1.2)
    pdf.bullet("What it shows", "Splits completed tasks into On-Time (teal) vs. Late (coral) across all four Base Priority levels.")
    pdf.bullet("Key finding", "80.8% of completed tasks met their deadline (Medium achieved 100%), while 3 of 5 late tasks were High priority.")
    pdf.bullet("Practical takeaway", "Starting High-priority technical labs 1-2 days earlier will eliminate most late submissions.")

    pdf.ln(0.5)
    pdf.sub_heading("Figure 6 (Chart 4): Estimated vs. Actual Effort (Completed Tasks by Category)")
    pdf.image(str(CHARTS_DIR / "04_effort_estimated_vs_actual.png"), x=30, w=150)
    pdf.ln(1.2)
    pdf.bullet("What it shows", "Compares planned Estimated Effort (navy) against logged Actual Effort (gold) in hours for each category.")
    pdf.bullet("Key finding", "Personal and Health match estimates closely, whereas Coding (10.3h vs 8.6h) and Project (6.9h vs 6.0h) run 15-20% over.")
    pdf.bullet("Practical takeaway", "Adding a 20% buffer to Coding and Project time estimates will make weekly study plans far more realistic.")

    # =========================================================================
    # PAGE 11: PHASE 4 - TESTING & EXCEPTION HANDLING (PART A)
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("4. Testing & Exception Handling (Phase 4 - 20 Marks)")

    pdf.sub_heading("4.1 Custom Exception Hierarchy (Zero Raw Crashes)")
    pdf.body_text(
        "Instead of letting Python stop abruptly with confusing tracebacks, Cadence defines four "
        "custom exception classes in cadence/exceptions.py. The CLI loop catches every exception, "
        "prints a clear [ERROR] message, and returns smoothly to the main menu:"
    )
    pdf.auto_table(
        headers=["Exception Class", "When It Is Raised", "How Cadence Handles It Safely"],
        rows=[
            ["CadenceError", "Base parent class for all app errors", "Catches any unexpected domain error cleanly in CLI."],
            ["ValidationError", "Bad title, invalid category/date, effort out of 1-1440", "Displays the exact rule violated so user can retry."],
            ["TaskNotFoundError", "User enters an ID that does not exist (e.g., 999)", "Informs user no task matches that ID; keeps data safe."],
            ["StorageError", "Malformed JSON, duplicate IDs, or disk read/write fail", "Never overwrites broken file; offers .bak backup recovery."],
        ],
        col_widths=(36, 68, 70),
        font_size=7.9,
        compact=True,
    )

    pdf.sub_heading("4.2 Additional Robustness Safeguards")
    pdf.bullet("Boolean-as-Integer Trap", "In Python, True behaves like 1. Validators explicitly reject booleans so True/False can never sneak in as an ID or effort value.")
    pdf.bullet("Empty Analytics Guards", "Running analytics on 0 tasks (or 0 completed tasks) skips division and completion-only charts instead of throwing ZeroDivisionError.")
    pdf.bullet("Keyboard Interrupts", "Pressing Ctrl+C or closing stdin (EOF) prints a polite goodbye message and exits cleanly.")

    pdf.sub_heading("4.3 Detailed Test Case Matrix (Valid, Invalid & Boundary Inputs)")
    pdf.auto_table(
        headers=["ID", "Type", "Test Scenario & Input", "Expected Result", "Status"],
        rows=[
            ["TC-01", "Valid", "Add task with lowercase 'coding', 'high', future date", "Normalized to 'Coding'/'High'; saved atomically", "PASS"],
            ["TC-02", "Valid", "Complete task pressing Enter for actual minutes", "Defaults actual_minutes to estimated_minutes", "PASS"],
            ["TC-03", "Valid", "Export tasks to CSV via Data Tools", "Creates CSV with effective_priority & is_overdue", "PASS"],
            ["TC-04", "Invalid", "Title is blank '   ' or 2 characters 'ab'", "Raises ValidationError (3-100 chars required)", "PASS"],
            ["TC-05", "Invalid", "Category 'Gaming', Priority 'Urgent', Status 'Cancelled'", "Raises ValidationError listing valid options", "PASS"],
            ["TC-06", "Invalid", "Malformed dates ('2026/12/02', '2026-02-30', '2026-2-5')", "Raises ValidationError requiring strict YYYY-MM-DD", "PASS"],
            ["TC-07", "Invalid", "Effort passed as True, 30.5, 'abc', or negative -5", "Raises ValidationError (whole number 1-1440)", "PASS"],
            ["TC-08", "Boundary", "Title length 3 & 100 (valid) vs 2 & 101 (invalid)", "Exact bounds accepted; 1 char outside rejected", "PASS"],
            ["TC-09", "Boundary", "Effort 1 & 1440 (valid) vs 0 & 1441 (invalid)", "Exact bounds accepted; 1 min outside rejected", "PASS"],
            ["TC-10", "Boundary", "New task due_date == today (valid) vs yesterday (invalid)", "Today accepted; yesterday rejected on creation", "PASS"],
            ["TC-11", "Edge", "Reopen Completed task; edit overdue keeping past date", "Reopen clears fields; unchanged past date allowed", "PASS"],
            ["TC-12", "Edge", "0 tasks analytics; corrupt JSON file in storage", "No crash; .bak backup preserves corrupt JSON", "PASS"],
        ],
        col_widths=(15, 19, 64, 61, 15),
        font_size=7.4,
        compact=True,
    )

    # =========================================================================
    # PAGE 12: PHASE 4 - REAL TESTING & RECOVERY SCREENSHOTS
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("4.4 Automated Test Suite & Recovery Screenshots")

    pdf.auto_table(
        headers=["Test Module", "Tests", "Focus Area Covered"],
        rows=[
            ["tests/test_models.py", "43", "Title/description/effort/date boundaries, normalization, escalation, bool/float rejection"],
            ["tests/test_storage.py", "6", "Atomic save/reload, missing file init, sample seeding, corrupt .bak backup, duplicate IDs, CSV"],
            ["tests/test_manager.py", "5", "CRUD flow, non-reused IDs, complete/reopen transitions, overdue-edit edge case, search/filter"],
            ["tests/test_analytics_and_visualizer.py", "4", "Controlled KPI math, 40-task sample charts, 0-task boundary, 0-completed boundary"],
            ["Total Automated Suite", "58", "100% pass rate in ~1.4 seconds via '.venv/bin/pytest -v'"],
        ],
        col_widths=(62, 16, 96),
        font_size=7.9,
        compact=True,
    )

    pdf.screenshot_figure(
        SCREENSHOTS_DIR / "03_corrupt_json_recovery.png",
        "Figure 7: Live Corrupt JSON StorageError detection and non-destructive .bak backup recovery.",
        width=166.0,
    )
    pdf.screenshot_figure(
        SCREENSHOTS_DIR / "04_pytest_58_passed.png",
        "Figure 8: Live automated pytest execution showing verbose module checks and all 58 tests passing.",
        width=166.0,
    )

    # =========================================================================
    # PAGE 13: PHASE 5 - EXECUTION GUIDE, GIT HISTORY, REFLECTIONS & CONCLUSION
    # =========================================================================
    pdf.add_page()
    pdf.section_heading("5. Execution Steps, Git History & Conclusion (Phase 5 - 20 Marks)")

    pdf.sub_heading("5.1 Easy Step-by-Step Setup & Execution Guide")
    setup_cmd = (
        "# Option A: Standard Python (pip)                 |  # Option B: Fast Setup (uv)\n"
        "python3 -m venv .venv                             |  uv venv --python 3.12 .venv\n"
        "source .venv/bin/activate                         |  uv pip install -r requirements.txt\n"
        "pip install -r requirements.txt                   |  .venv/bin/python main.py\n"
        "python main.py                                    |  .venv/bin/pytest -v\n"
        "pytest -v                                         |  .venv/bin/python report/generate_report.py"
    )
    pdf.code_block(setup_cmd, font_size=7.0)

    pdf.sub_heading("5.2 Incremental Git Commit History (Built Step-by-Step)")
    pdf.auto_table(
        headers=["Commit", "Phase", "Summary of Work Committed"],
        rows=[
            ["1", "Setup", "chore: initialize Cadence project structure, glossary, and ADRs"],
            ["2", "Phase 1", "docs(phase-1): add system design plan, schema, and priority rules"],
            ["3", "Phase 2", "feat(phase-2): implement task model, validation, exceptions, and JSON/CSV storage"],
            ["4", "Phase 2", "feat(phase-2): add unified interactive CLI and 40-task sample dataset"],
            ["5", "Phase 3", "feat(phase-3): add Pandas productivity analytics and Matplotlib chart generation"],
            ["6", "Phase 4", "test(phase-4): add valid, invalid, and boundary test suite (58 passed)"],
            ["7", "Phase 5", "docs(phase-5): add README, captured output traces, charts, and PDF report"],
            ["8", "Phase 5", "docs(phase-5): embed real terminal screenshots and authentic academic report layout"],
        ],
        col_widths=(16, 22, 136),
        font_size=7.9,
        compact=True,
    )

    pdf.sub_heading("5.3 Key Learnings & Future Enhancements")
    pdf.bullet("Key Learnings", "Designing clean modular Python packages, validating edge cases (like booleans and dates), protecting files with atomic JSON writes, analyzing real datasets with Pandas, creating clear Matplotlib charts, and verifying reliability with pytest and Git.")
    pdf.bullet("Future Scope", "Adding recurring weekly tasks (e.g., repeating study habits), optional email/desktop deadline reminders, and a lightweight web dashboard built on top of the exact same cadence/ Python modules.")

    pdf.sub_heading("5.4 Conclusion")
    pdf.body_text(
        "Cadence achieves every objective of the CSE101 Python Programming Capstone as one integrated, "
        "easy-to-use application. By combining structured task management, automatic deadline priority "
        "escalation, crash-safe JSON storage, Pandas productivity metrics, four visual charts, real "
        "verified terminal screenshots, and 58 passing automated tests, it delivers both practical "
        "daily value and clean, viva-ready software engineering."
    )

    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT_PDF))
    return OUTPUT_PDF


if __name__ == "__main__":
    path = build_report()
    print(f"Generated PDF report: {path} ({path.stat().st_size / 1024:.1f} KB)")
