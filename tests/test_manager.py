"""Tests for TaskManager CRUD, lifecycle transitions, search, and edge cases."""

from datetime import date
from pathlib import Path

import pytest

from cadence.exceptions import TaskNotFoundError, ValidationError
from cadence.models import Task
from cadence.manager import TaskManager
from cadence.storage import JsonTaskStorage

TODAY = date(2026, 12, 2)


def _make_manager(tmp_path: Path) -> TaskManager:
    return TaskManager(JsonTaskStorage(tmp_path / "tasks.json"))


def test_add_get_list_and_non_reused_ids(tmp_path: Path) -> None:
    mgr = _make_manager(tmp_path)
    t1 = mgr.add_task("Task One", "Coding", "Low", "2026-12-10", 30, today=TODAY)
    t2 = mgr.add_task("Task Two", "Academic", "High", "2026-12-03", 60, today=TODAY)
    assert t1.id == 1 and t2.id == 2

    # High due in 1 day -> Effective Critical, sorted before Low
    ordered = mgr.list_tasks(today=TODAY)
    assert [t.id for t in ordered] == [2, 1]

    mgr.delete_task(2)
    t3 = mgr.add_task("Task Three", "Health", "Medium", "2026-12-06", 20, today=TODAY)
    assert t3.id == 3  # Deleted ID 2 is never reused


def test_complete_defaults_actual_minutes_and_reopen_clears_fields(tmp_path: Path) -> None:
    mgr = _make_manager(tmp_path)
    t1 = mgr.add_task("Study Stats", "Academic", "Medium", "2026-12-05", 50, today=TODAY)

    done = mgr.complete_task(t1.id, today=TODAY)
    assert done.status == "Completed"
    assert done.completed_at == "2026-12-02"
    assert done.actual_minutes == 50

    reopened = mgr.update_task(t1.id, status="In Progress", today=TODAY)
    assert reopened.status == "In Progress"
    assert reopened.completed_at is None
    assert reopened.actual_minutes is None


def test_update_overdue_task_keeps_existing_past_due_date_but_rejects_new_past_date(
    tmp_path: Path,
) -> None:
    storage = JsonTaskStorage(tmp_path / "tasks.json")
    overdue_task = Task(
        id=1,
        title="Overdue Worksheet",
        description="",
        category="Academic",
        base_priority="High",
        due_date="2026-11-28",
        status="Pending",
        estimated_minutes=45,
        created_at="2026-11-20",
    )
    storage.save([overdue_task], next_id=2)
    mgr = TaskManager(storage)

    # Keeping unchanged past due_date while editing title/status is allowed
    updated = mgr.update_task(
        1,
        title="Overdue Worksheet (Revised)",
        due_date="2026-11-28",
        status="In Progress",
        today=TODAY,
    )
    assert updated.title == "Overdue Worksheet (Revised)"
    assert updated.due_date == "2026-11-28"

    # Changing due_date to a *new* past date on an incomplete task is rejected
    with pytest.raises(ValidationError):
        mgr.update_task(1, due_date="2026-11-30", today=TODAY)


def test_missing_task_id_raises_not_found(tmp_path: Path) -> None:
    mgr = _make_manager(tmp_path)
    with pytest.raises(TaskNotFoundError):
        mgr.get_task(999)
    with pytest.raises(TaskNotFoundError):
        mgr.update_task(999, title="Nope", today=TODAY)
    with pytest.raises(TaskNotFoundError):
        mgr.complete_task(999, today=TODAY)
    with pytest.raises(TaskNotFoundError):
        mgr.delete_task(999)


def test_search_and_overdue_filter(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "tasks.json")
    storage.save(
        [
            Task(
                id=1,
                title="Pandas DataFrame Lab",
                description="Groupby practice",
                category="Coding",
                base_priority="High",
                due_date="2026-11-29",
                status="Pending",
                estimated_minutes=60,
                created_at="2026-11-25",
            ),
            Task(
                id=2,
                title="Morning Walk",
                description="Healthy routine with podcast",
                category="Health",
                base_priority="Low",
                due_date="2026-12-08",
                status="Pending",
                estimated_minutes=30,
                created_at="2026-12-01",
            ),
        ],
        next_id=3,
    )
    mgr = TaskManager(storage)

    assert len(mgr.search_tasks("groupby", today=TODAY)) == 1
    assert len(mgr.search_tasks("PANDAS", category="Coding", today=TODAY)) == 1
    assert len(mgr.list_tasks(overdue_only=True, today=TODAY)) == 1
