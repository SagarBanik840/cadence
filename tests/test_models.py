"""Valid, invalid, and boundary tests for Task validation and priority rules."""

from datetime import date

import pytest

from cadence.exceptions import ValidationError
from cadence.models import (
    Task,
    validate_category,
    validate_date_str,
    validate_description,
    validate_effort_minutes,
    validate_priority,
    validate_status,
    validate_title,
)

TODAY = date(2026, 12, 2)


# --- Valid Input Tests ---


def test_case_insensitive_normalization() -> None:
    assert validate_category("coding") == "Coding"
    assert validate_category("  ACADEMIC ") == "Academic"
    assert validate_priority("high") == "High"
    assert validate_status("in progress") == "In Progress"


def test_task_round_trip_dict() -> None:
    raw = {
        "id": 10,
        "title": "Finish Python Lab",
        "description": "Complete exercises 1-5",
        "category": "Coding",
        "base_priority": "Medium",
        "due_date": "2026-12-05",
        "status": "Completed",
        "estimated_minutes": 60,
        "created_at": "2026-12-01",
        "completed_at": "2026-12-02",
        "actual_minutes": 55,
    }
    task = Task.from_dict(raw)
    assert task.to_dict() == raw
    assert task.is_on_time() is True
    assert task.is_overdue(TODAY) is False


# --- Boundary Input Tests ---


@pytest.mark.parametrize("length", [3, 100])
def test_title_boundary_valid(length: int) -> None:
    text = "a" * length
    assert validate_title(text) == text


@pytest.mark.parametrize("length", [0, 2, 101])
def test_title_boundary_invalid(length: int) -> None:
    with pytest.raises(ValidationError):
        validate_title("a" * length)


def test_description_boundary() -> None:
    assert validate_description("x" * 300) == "x" * 300
    assert validate_description(None) == ""
    with pytest.raises(ValidationError):
        validate_description("x" * 301)


@pytest.mark.parametrize("minutes", [1, 1440, "1", "1440"])
def test_effort_boundary_valid(minutes: int | str) -> None:
    assert validate_effort_minutes(minutes) in (1, 1440)


@pytest.mark.parametrize("minutes", [0, -1, 1441, "0", "1441"])
def test_effort_boundary_invalid(minutes: int | str) -> None:
    with pytest.raises(ValidationError):
        validate_effort_minutes(minutes)


def test_due_date_today_vs_yesterday_boundary() -> None:
    assert validate_date_str("2026-12-02", allow_past=False, today=TODAY) == "2026-12-02"
    with pytest.raises(ValidationError):
        validate_date_str("2026-12-01", allow_past=False, today=TODAY)


@pytest.mark.parametrize(
    ("base_priority", "due_date", "expected_effective", "expected_overdue"),
    [
        ("Low", "2026-12-05", "Low", False),        # 3 days left -> no escalation
        ("Low", "2026-12-04", "Medium", False),     # 2 days left -> +1 tier
        ("Medium", "2026-12-02", "High", False),    # 0 days left (today) -> +1 tier
        ("High", "2026-12-03", "Critical", False),  # 1 day left -> +1 tier
        ("Critical", "2026-12-03", "Critical", False),  # already Critical -> capped
        ("Low", "2026-12-01", "Critical", True),    # -1 day (overdue) -> Critical + overdue
    ],
)
def test_priority_escalation_and_overdue_boundaries(
    base_priority: str,
    due_date: str,
    expected_effective: str,
    expected_overdue: bool,
) -> None:
    task = Task(
        id=1,
        title="Escalation Check",
        description="",
        category="Academic",
        base_priority=base_priority,
        due_date=due_date,
        status="Pending",
        estimated_minutes=30,
        created_at="2026-11-25",
    )
    assert task.effective_priority(TODAY) == expected_effective
    assert task.is_overdue(TODAY) is expected_overdue


def test_completed_task_never_escalates_or_becomes_overdue() -> None:
    task = Task(
        id=2,
        title="Done Task",
        description="",
        category="Personal",
        base_priority="Low",
        due_date="2026-11-20",
        status="Completed",
        estimated_minutes=20,
        created_at="2026-11-18",
        completed_at="2026-11-22",
        actual_minutes=25,
    )
    assert task.effective_priority(TODAY) == "Low"
    assert task.is_overdue(TODAY) is False
    assert task.is_on_time() is False


# --- Invalid Input Tests ---


@pytest.mark.parametrize("bad_title", ["   ", "\t\n", 123, None])
def test_invalid_titles(bad_title: object) -> None:
    with pytest.raises(ValidationError):
        validate_title(bad_title)


def test_invalid_category_priority_status() -> None:
    with pytest.raises(ValidationError):
        validate_category("Gaming")
    with pytest.raises(ValidationError):
        validate_priority("Urgent")
    with pytest.raises(ValidationError):
        validate_status("Cancelled")


@pytest.mark.parametrize("bad_date", ["2026/12/02", "2026-2-5", "2026-02-30", "20261202", "not-a-date"])
def test_invalid_dates(bad_date: str) -> None:
    with pytest.raises(ValidationError):
        validate_date_str(bad_date)


@pytest.mark.parametrize("bad_effort", [True, False, 30.5, "30.5", "abc", "", None])
def test_invalid_effort_types(bad_effort: object) -> None:
    with pytest.raises(ValidationError):
        validate_effort_minutes(bad_effort)


def test_from_dict_rejects_bool_id_and_inconsistent_completion_fields() -> None:
    with pytest.raises(ValidationError):
        Task.from_dict(
            {
                "id": True,
                "title": "Boolean ID Test",
                "description": "",
                "category": "Coding",
                "base_priority": "Low",
                "due_date": "2026-12-10",
                "status": "Pending",
                "estimated_minutes": 30,
                "created_at": "2026-12-01",
            }
        )

    with pytest.raises(ValidationError):
        Task.from_dict(
            {
                "id": 5,
                "title": "Pending with completed_at",
                "description": "",
                "category": "Coding",
                "base_priority": "Low",
                "due_date": "2026-12-10",
                "status": "Pending",
                "estimated_minutes": 30,
                "created_at": "2026-12-01",
                "completed_at": "2026-12-02",
                "actual_minutes": 30,
            }
        )
