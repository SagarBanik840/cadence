"""Service layer for managing Cadence Tasks (CRUD, search, filter, and lifecycle)."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from cadence.exceptions import TaskNotFoundError
from cadence.models import (
    PRIORITY_RANK,
    Task,
    validate_category,
    validate_date_str,
    validate_description,
    validate_effort_minutes,
    validate_priority,
    validate_status,
    validate_title,
)
from cadence.storage import JsonTaskStorage


class TaskManager:
    """Coordinates Task operations and keeps persistent storage synchronized."""

    def __init__(self, storage: JsonTaskStorage) -> None:
        self.storage = storage

    def _sort_tasks(self, tasks: list[Task], today: date | None = None) -> list[Task]:
        """Sort incomplete tasks first by Effective Priority, Due Date, and ID."""
        return sorted(
            tasks,
            key=lambda t: (
                t.status == "Completed",
                -PRIORITY_RANK[t.effective_priority(today)],
                t.due_date,
                t.id,
            ),
        )

    def list_tasks(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        priority: str | None = None,
        overdue_only: bool = False,
        today: date | None = None,
    ) -> list[Task]:
        """Return tasks matching optional filters, sorted by Effective Priority."""
        tasks, _ = self.storage.load()

        status_filter = validate_status(status) if status is not None else None
        category_filter = validate_category(category) if category is not None else None
        priority_filter = validate_priority(priority) if priority is not None else None

        filtered: list[Task] = []
        for task in tasks:
            if status_filter and task.status != status_filter:
                continue
            if category_filter and task.category != category_filter:
                continue
            if priority_filter and task.base_priority != priority_filter:
                continue
            if overdue_only and not task.is_overdue(today):
                continue
            filtered.append(task)

        return self._sort_tasks(filtered, today=today)

    def get_task(self, task_id: int) -> Task:
        """Fetch a single Task by ID or raise TaskNotFoundError."""
        tasks, _ = self.storage.load()
        for task in tasks:
            if task.id == task_id:
                return task
        raise TaskNotFoundError(f"No task found with ID {task_id}.")

    def add_task(
        self,
        title: str,
        category: str,
        base_priority: str,
        due_date: str,
        estimated_minutes: Any,
        description: str = "",
        today: date | None = None,
    ) -> Task:
        """Validate inputs, create a new Pending Task, and save atomically."""
        reference_today = today or date.today()
        tasks, next_id = self.storage.load()

        new_task = Task(
            id=next_id,
            title=validate_title(title),
            description=validate_description(description),
            category=validate_category(category),
            base_priority=validate_priority(base_priority),
            due_date=validate_date_str(
                due_date,
                field_name="due_date",
                allow_past=False,
                today=reference_today,
            ),
            status="Pending",
            estimated_minutes=validate_effort_minutes(
                estimated_minutes, "estimated_minutes"
            ),
            created_at=reference_today.isoformat(),
            completed_at=None,
            actual_minutes=None,
        )

        tasks.append(new_task)
        self.storage.save(tasks, next_id + 1)
        return new_task

    def update_task(
        self,
        task_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        category: str | None = None,
        base_priority: str | None = None,
        due_date: str | None = None,
        estimated_minutes: Any = None,
        status: str | None = None,
        actual_minutes: Any = None,
        today: date | None = None,
    ) -> Task:
        """Update selected fields of an existing Task and enforce lifecycle rules."""
        reference_today = today or date.today()
        tasks, next_id = self.storage.load()

        target: Task | None = None
        for task in tasks:
            if task.id == task_id:
                target = task
                break
        if target is None:
            raise TaskNotFoundError(f"No task found with ID {task_id}.")

        new_title = validate_title(title) if title is not None else target.title
        new_desc = (
            validate_description(description)
            if description is not None
            else target.description
        )
        new_category = (
            validate_category(category) if category is not None else target.category
        )
        new_priority = (
            validate_priority(base_priority)
            if base_priority is not None
            else target.base_priority
        )
        new_estimated = (
            validate_effort_minutes(estimated_minutes, "estimated_minutes")
            if estimated_minutes is not None
            else target.estimated_minutes
        )
        new_status = validate_status(status) if status is not None else target.status

        # Preserve an existing past due_date when unchanged; reject a *new* past date on open tasks.
        if due_date is None or due_date.strip() == target.due_date:
            new_due_date = target.due_date
        else:
            new_due_date = validate_date_str(
                due_date,
                field_name="due_date",
                allow_past=(new_status == "Completed"),
                today=reference_today,
            )

        if new_status == "Completed":
            new_completed_at = target.completed_at or reference_today.isoformat()
            if actual_minutes is not None:
                new_actual = validate_effort_minutes(actual_minutes, "actual_minutes")
            elif target.actual_minutes is not None:
                new_actual = target.actual_minutes
            else:
                new_actual = new_estimated
        else:
            # Reopening a Completed task clears completion date and actual effort.
            new_completed_at = None
            new_actual = None

        target.title = new_title
        target.description = new_desc
        target.category = new_category
        target.base_priority = new_priority
        target.due_date = new_due_date
        target.estimated_minutes = new_estimated
        target.status = new_status
        target.completed_at = new_completed_at
        target.actual_minutes = new_actual

        self.storage.save(tasks, next_id)
        return target

    def complete_task(
        self,
        task_id: int,
        actual_minutes: Any = None,
        today: date | None = None,
    ) -> Task:
        """Mark a Task Completed, defaulting actual_minutes to estimated_minutes if omitted."""
        return self.update_task(
            task_id,
            status="Completed",
            actual_minutes=actual_minutes,
            today=today,
        )

    def delete_task(self, task_id: int) -> Task:
        """Permanently delete a Task without reusing its ID."""
        tasks, next_id = self.storage.load()
        for index, task in enumerate(tasks):
            if task.id == task_id:
                removed = tasks.pop(index)
                self.storage.save(tasks, next_id)
                return removed
        raise TaskNotFoundError(f"No task found with ID {task_id}.")

    def search_tasks(
        self,
        keyword: str = "",
        *,
        category: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        today: date | None = None,
    ) -> list[Task]:
        """Search tasks case-insensitively by keyword across title and description."""
        candidates = self.list_tasks(
            status=status,
            category=category,
            priority=priority,
            today=today,
        )
        needle = keyword.strip().lower()
        if not needle:
            return candidates
        return [
            task
            for task in candidates
            if needle in task.title.lower() or needle in task.description.lower()
        ]

    def export_csv(self, export_path: Path, today: date | None = None) -> Path:
        """Export all current tasks to a CSV file."""
        tasks = self.list_tasks(today=today)
        return self.storage.export_to_csv(tasks, export_path, today=today)

    def reset_to_sample(self) -> int:
        """Restore the live storage file from the bundled sample dataset."""
        return self.storage.reset_to_sample()

    def clear_all_tasks(self) -> None:
        """Reset storage to an empty task list."""
        self.storage.save([], next_id=1)
