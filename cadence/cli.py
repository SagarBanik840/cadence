"""Unified interactive menu-driven CLI for Cadence."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from cadence.analytics import analyze_productivity, format_productivity_report
from cadence.exceptions import CadenceError, StorageError, TaskNotFoundError, ValidationError
from cadence.manager import TaskManager
from cadence.models import CATEGORIES, PRIORITIES, STATUSES, Task
from cadence.visualizer import generate_all_charts


def _truncate(text: str, width: int) -> str:
    """Shorten text cleanly with '...' if it exceeds column width."""
    if len(text) <= width:
        return text
    return text[: max(0, width - 3)] + "..."


def format_task_table(tasks: list[Task], today: date | None = None) -> str:
    """Render a list of Tasks as a clean ASCII-bordered table."""
    if not tasks:
        return "No matching tasks found."

    headers = [
        ("ID", 4),
        ("Title", 32),
        ("Category", 10),
        ("Priority", 17),
        ("Due Date", 10),
        ("Status", 22),
        ("Est/Act(m)", 10),
    ]
    border = "+" + "+".join("-" * (w + 2) for _, w in headers) + "+"
    header_line = (
        "|"
        + "|".join(f" {name:<{w}} " for name, w in headers)
        + "|"
    )

    lines = [border, header_line, border]
    for task in tasks:
        eff = task.effective_priority(today)
        if eff != task.base_priority:
            priority_text = f"{task.base_priority}->{eff}"
        else:
            priority_text = task.base_priority

        status_text = (
            f"{task.status} [OVERDUE]" if task.is_overdue(today) else task.status
        )
        act_str = str(task.actual_minutes) if task.actual_minutes is not None else "-"
        effort_text = f"{task.estimated_minutes}/{act_str}"

        values = [
            str(task.id),
            _truncate(task.title, 32),
            task.category,
            _truncate(priority_text, 17),
            task.due_date,
            _truncate(status_text, 22),
            effort_text,
        ]
        row_line = (
            "|"
            + "|".join(f" {val:<{w}} " for val, (_, w) in zip(values, headers))
            + "|"
        )
        lines.append(row_line)

    lines.append(border)
    return "\n".join(lines)


class CadenceCLI:
    """Interactive terminal interface for managing Tasks and viewing analytics."""

    def __init__(
        self,
        manager: TaskManager,
        charts_dir: Path | None = None,
        export_path: Path | None = None,
    ) -> None:
        self.manager = manager
        self.charts_dir = Path(charts_dir) if charts_dir else Path("outputs/charts")
        self.export_path = (
            Path(export_path) if export_path else Path("outputs/tasks_export.csv")
        )

    def _prompt(self, label: str) -> str:
        return input(label).strip()

    def _prompt_task_id(self, prompt_text: str = "Enter Task ID: ") -> int:
        raw = self._prompt(prompt_text)
        if not raw.isdigit() or int(raw) < 1:
            raise ValidationError("Task ID must be a positive whole number.")
        return int(raw)

    def _startup_check(self) -> bool:
        """Initialize storage and recover cleanly if the JSON file is corrupted."""
        try:
            seeded = self.manager.storage.ensure_initialized()
            tasks, _ = self.manager.storage.load()
            if seeded:
                print(
                    f"[INFO] First run detected: seeded {len(tasks)} sample tasks into "
                    f"{self.manager.storage.file_path}."
                )
            return True
        except StorageError as exc:
            print(f"\n[STORAGE ERROR] {exc}")
            choice = self._prompt(
                "Back up the corrupt file to .bak and start fresh? (y/N): "
            ).lower()
            if choice == "y":
                backup_path = self.manager.storage.backup_corrupt_file()
                print(f"[RECOVERED] Corrupt file backed up to: {backup_path}")
                print("[RECOVERED] Initialized a clean empty task store.")
                return True
            print("Exiting without modifying the storage file.")
            return False

    def _print_menu(self) -> None:
        print("\n" + "=" * 56)
        print("  CADENCE - Personal Productivity Management System")
        print("=" * 56)
        print("  1. Add Task")
        print("  2. View Tasks")
        print("  3. Update Task")
        print("  4. Mark Task Completed")
        print("  5. Delete Task")
        print("  6. Search Tasks")
        print("  7. Productivity Analytics & Charts")
        print("  8. Data Tools (Export CSV / Reset Sample / Clear)")
        print("  0. Exit")
        print("-" * 56)

    def _handle_add_task(self) -> None:
        print("\n--- Add New Task ---")
        title = self._prompt("Title (3-100 chars): ")
        description = self._prompt("Description (optional, Enter to skip): ")
        category = self._prompt(f"Category ({', '.join(CATEGORIES)}): ")
        base_priority = self._prompt(f"Base Priority ({', '.join(PRIORITIES)}): ")
        due_date = self._prompt("Due Date (YYYY-MM-DD, >= today): ")
        estimated = self._prompt("Estimated Effort in minutes (1-1440): ")

        task = self.manager.add_task(
            title=title,
            description=description,
            category=category,
            base_priority=base_priority,
            due_date=due_date,
            estimated_minutes=estimated,
        )
        print(
            f"[OK] Added Task #{task.id}: '{task.title}' "
            f"[{task.category} | Base: {task.base_priority} | Effective: {task.effective_priority()}]"
        )

    def _handle_view_tasks(self) -> None:
        print("\n--- View Tasks ---")
        print("Filter: [Enter] All | [1] By Status | [2] By Category | [3] By Priority | [4] Overdue Only")
        mode = self._prompt("Choose filter: ")

        status = category = priority = None
        overdue_only = False

        if mode == "1":
            status = self._prompt(f"Status ({', '.join(STATUSES)}): ")
        elif mode == "2":
            category = self._prompt(f"Category ({', '.join(CATEGORIES)}): ")
        elif mode == "3":
            priority = self._prompt(f"Base Priority ({', '.join(PRIORITIES)}): ")
        elif mode == "4":
            overdue_only = True
        elif mode != "":
            raise ValidationError("Invalid filter selection. Choose 1-4 or press Enter for all.")

        tasks = self.manager.list_tasks(
            status=status,
            category=category,
            priority=priority,
            overdue_only=overdue_only,
        )
        print(f"\nShowing {len(tasks)} task(s):")
        print(format_task_table(tasks))

    def _handle_update_task(self) -> None:
        print("\n--- Update Task ---")
        task_id = self._prompt_task_id()
        current = self.manager.get_task(task_id)
        print(
            f"Editing Task #{current.id}: '{current.title}' "
            f"[{current.category} | {current.base_priority} | Due {current.due_date} | {current.status}]"
        )
        print("Press Enter on any field to keep its current value.")

        title_in = self._prompt(f"Title [{current.title}]: ")
        desc_in = self._prompt(f"Description [{current.description or '(empty)'}]: ")
        cat_in = self._prompt(f"Category ({', '.join(CATEGORIES)}) [{current.category}]: ")
        prio_in = self._prompt(f"Base Priority ({', '.join(PRIORITIES)}) [{current.base_priority}]: ")
        due_in = self._prompt(f"Due Date (YYYY-MM-DD) [{current.due_date}]: ")
        est_in = self._prompt(f"Estimated Minutes [{current.estimated_minutes}]: ")
        status_in = self._prompt(f"Status ({', '.join(STATUSES)}) [{current.status}]: ")

        actual_in: str | None = None
        target_status = status_in if status_in else current.status
        if target_status.strip().lower() == "completed":
            default_actual = current.actual_minutes or (
                int(est_in) if est_in.isdigit() else current.estimated_minutes
            )
            raw_actual = self._prompt(
                f"Actual Effort minutes [Enter for {default_actual}]: "
            )
            if raw_actual:
                actual_in = raw_actual

        updated = self.manager.update_task(
            task_id,
            title=title_in or None,
            description=desc_in if desc_in != "" else None,
            category=cat_in or None,
            base_priority=prio_in or None,
            due_date=due_in or None,
            estimated_minutes=est_in or None,
            status=status_in or None,
            actual_minutes=actual_in,
        )
        print(
            f"[OK] Updated Task #{updated.id}: '{updated.title}' "
            f"[{updated.status} | Due {updated.due_date} | Effective: {updated.effective_priority()}]"
        )

    def _handle_complete_task(self) -> None:
        print("\n--- Mark Task Completed ---")
        task_id = self._prompt_task_id()
        current = self.manager.get_task(task_id)
        raw_actual = self._prompt(
            f"Actual Effort minutes for '{current.title}' "
            f"[Enter to use estimate {current.estimated_minutes}m]: "
        )
        completed = self.manager.complete_task(
            task_id,
            actual_minutes=raw_actual or None,
        )
        timeliness = "On-Time" if completed.is_on_time() else "Late"
        print(
            f"[OK] Completed Task #{completed.id} on {completed.completed_at} "
            f"({timeliness}, Actual Effort: {completed.actual_minutes}m)."
        )

    def _handle_delete_task(self) -> None:
        print("\n--- Delete Task ---")
        task_id = self._prompt_task_id()
        current = self.manager.get_task(task_id)
        print(
            f"Task #{current.id}: '{current.title}' "
            f"[{current.category} | {current.status} | Due {current.due_date}]"
        )
        confirm = self._prompt("Are you sure you want to permanently delete this task? (y/N): ").lower()
        if confirm == "y":
            removed = self.manager.delete_task(task_id)
            print(f"[OK] Deleted Task #{removed.id}: '{removed.title}'.")
        else:
            print("[CANCELLED] Task was not deleted.")

    def _handle_search_tasks(self) -> None:
        print("\n--- Search Tasks ---")
        keyword = self._prompt("Keyword (title/description, Enter for any): ")
        category = self._prompt(f"Filter Category ({', '.join(CATEGORIES)}, Enter to skip): ")
        status = self._prompt(f"Filter Status ({', '.join(STATUSES)}, Enter to skip): ")
        priority = self._prompt(f"Filter Base Priority ({', '.join(PRIORITIES)}, Enter to skip): ")

        matches = self.manager.search_tasks(
            keyword=keyword,
            category=category or None,
            status=status or None,
            priority=priority or None,
        )
        print(f"\nFound {len(matches)} matching task(s):")
        print(format_task_table(matches))

    def _handle_analytics(self) -> None:
        print("\n--- Productivity Analytics & Charts ---")
        tasks = self.manager.list_tasks()
        summary = analyze_productivity(tasks)
        print(format_productivity_report(summary))

        if summary["is_empty"]:
            print("[INFO] Skipping chart generation because there are no tasks.")
            return

        charts = generate_all_charts(summary, self.charts_dir)
        print(f"\n[OK] Generated {len(charts)} chart(s) in {self.charts_dir}:")
        for path in charts:
            print(f"  - {path}")
        if summary["status_counts"].get("Completed", 0) == 0:
            print(
                "[INFO] Completion-only charts (priority timeliness & effort comparison) "
                "were skipped because no tasks are Completed yet."
            )

    def _handle_data_tools(self) -> None:
        print("\n--- Data Tools ---")
        print("  1. Export tasks to CSV")
        print("  2. Load / Reset 40-task sample dataset")
        print("  3. Clear all tasks (start fresh)")
        print("  0. Back to main menu")
        choice = self._prompt("Choose an option: ")

        if choice == "1":
            out_path = self.manager.export_csv(self.export_path)
            print(f"[OK] Exported tasks to CSV: {out_path}")
        elif choice == "2":
            confirm = self._prompt("Replace current tasks with the 40-task sample dataset? (y/N): ").lower()
            if confirm == "y":
                count = self.manager.reset_to_sample()
                print(f"[OK] Loaded {count} sample tasks.")
            else:
                print("[CANCELLED] Current data kept unchanged.")
        elif choice == "3":
            confirm = self._prompt("Clear ALL tasks and start with an empty list? (y/N): ").lower()
            if confirm == "y":
                self.manager.clear_all_tasks()
                print("[OK] All tasks cleared.")
            else:
                print("[CANCELLED] Current data kept unchanged.")
        elif choice == "0":
            return
        else:
            raise ValidationError("Invalid Data Tools option. Choose 0-3.")

    def run(self) -> None:
        """Start the interactive menu loop."""
        if not self._startup_check():
            return

        handlers = {
            "1": self._handle_add_task,
            "2": self._handle_view_tasks,
            "3": self._handle_update_task,
            "4": self._handle_complete_task,
            "5": self._handle_delete_task,
            "6": self._handle_search_tasks,
            "7": self._handle_analytics,
            "8": self._handle_data_tools,
        }

        while True:
            try:
                self._print_menu()
                choice = self._prompt("Select an option (0-8): ")
                if choice == "0":
                    print("Goodbye! Stay consistent with Cadence.")
                    break
                action = handlers.get(choice)
                if action is None:
                    print("[ERROR] Invalid option. Please enter a number from 0 to 8.")
                    continue
                action()
            except (ValidationError, TaskNotFoundError, StorageError, CadenceError) as exc:
                print(f"[ERROR] {exc}")
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye! Exiting Cadence safely.")
                break
