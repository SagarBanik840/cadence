"""Domain model, constants, validation helpers, and priority rules for Cadence."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

from cadence.exceptions import ValidationError

CATEGORIES: tuple[str, ...] = ("Academic", "Coding", "Project", "Personal", "Health")
PRIORITIES: tuple[str, ...] = ("Low", "Medium", "High", "Critical")
PRIORITY_RANK: dict[str, int] = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4,
}
STATUSES: tuple[str, ...] = ("Pending", "In Progress", "Completed")

TITLE_MIN_LEN = 3
TITLE_MAX_LEN = 100
DESC_MAX_LEN = 300
EFFORT_MIN_MINUTES = 1
EFFORT_MAX_MINUTES = 1440

_CATEGORY_LOOKUP = {item.lower(): item for item in CATEGORIES}
_PRIORITY_LOOKUP = {item.lower(): item for item in PRIORITIES}
_STATUS_LOOKUP = {item.lower(): item for item in STATUSES}


def validate_title(value: Any) -> str:
    """Validate and normalize a Task title (3 to 100 non-blank characters)."""
    if not isinstance(value, str):
        raise ValidationError("Title must be text.")
    cleaned = value.strip()
    if len(cleaned) < TITLE_MIN_LEN or len(cleaned) > TITLE_MAX_LEN:
        raise ValidationError(
            f"Title must be between {TITLE_MIN_LEN} and {TITLE_MAX_LEN} characters."
        )
    return cleaned


def validate_description(value: Any) -> str:
    """Validate and normalize an optional Task description (0 to 300 characters)."""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError("Description must be text.")
    cleaned = value.strip()
    if len(cleaned) > DESC_MAX_LEN:
        raise ValidationError(
            f"Description cannot exceed {DESC_MAX_LEN} characters."
        )
    return cleaned


def validate_category(value: Any) -> str:
    """Validate a Category name case-insensitively and return canonical casing."""
    if not isinstance(value, str):
        raise ValidationError(
            f"Category must be one of: {', '.join(CATEGORIES)}."
        )
    canonical = _CATEGORY_LOOKUP.get(value.strip().lower())
    if canonical is None:
        raise ValidationError(
            f"Invalid category '{value}'. Choose from: {', '.join(CATEGORIES)}."
        )
    return canonical


def validate_priority(value: Any) -> str:
    """Validate a Base Priority level case-insensitively and return canonical casing."""
    if not isinstance(value, str):
        raise ValidationError(
            f"Priority must be one of: {', '.join(PRIORITIES)}."
        )
    canonical = _PRIORITY_LOOKUP.get(value.strip().lower())
    if canonical is None:
        raise ValidationError(
            f"Invalid priority '{value}'. Choose from: {', '.join(PRIORITIES)}."
        )
    return canonical


def validate_status(value: Any) -> str:
    """Validate a Task Status case-insensitively and return canonical casing."""
    if not isinstance(value, str):
        raise ValidationError(
            f"Status must be one of: {', '.join(STATUSES)}."
        )
    canonical = _STATUS_LOOKUP.get(value.strip().lower())
    if canonical is None:
        raise ValidationError(
            f"Invalid status '{value}'. Choose from: {', '.join(STATUSES)}."
        )
    return canonical


def validate_date_str(
    value: Any,
    field_name: str = "due_date",
    allow_past: bool = True,
    today: date | None = None,
) -> str:
    """Validate a strict YYYY-MM-DD ISO date string."""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a date in YYYY-MM-DD format.")
    cleaned = value.strip()
    if len(cleaned) != 10 or cleaned[4] != "-" or cleaned[7] != "-":
        raise ValidationError(
            f"Invalid {field_name} '{value}'. Use strict YYYY-MM-DD format (e.g., 2026-12-10)."
        )
    try:
        parsed = date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValidationError(
            f"Invalid {field_name} '{value}'. Please enter a real calendar date (YYYY-MM-DD)."
        ) from exc

    reference_today = today or date.today()
    if not allow_past and parsed < reference_today:
        raise ValidationError(
            f"{field_name} ({cleaned}) cannot be earlier than today ({reference_today.isoformat()})."
        )
    return cleaned


def validate_effort_minutes(
    value: Any,
    field_name: str = "estimated_minutes",
) -> int:
    """Validate Effort in positive whole minutes (1 to 1440)."""
    if isinstance(value, bool):
        raise ValidationError(f"{field_name} must be a whole number of minutes.")

    if isinstance(value, int):
        minutes = value
    elif isinstance(value, str):
        cleaned = value.strip()
        if not cleaned or not (
            cleaned.isdigit() or (cleaned.startswith("-") and cleaned[1:].isdigit())
        ):
            raise ValidationError(
                f"{field_name} must be a whole number between {EFFORT_MIN_MINUTES} and {EFFORT_MAX_MINUTES}."
            )
        minutes = int(cleaned)
    else:
        raise ValidationError(
            f"{field_name} must be a whole number between {EFFORT_MIN_MINUTES} and {EFFORT_MAX_MINUTES}."
        )

    if minutes < EFFORT_MIN_MINUTES or minutes > EFFORT_MAX_MINUTES:
        raise ValidationError(
            f"{field_name} must be between {EFFORT_MIN_MINUTES} and {EFFORT_MAX_MINUTES} minutes."
        )
    return minutes


@dataclass
class Task:
    """Represents a single tracked unit of work in Cadence."""

    id: int
    title: str
    description: str
    category: str
    base_priority: str
    due_date: str
    status: str
    estimated_minutes: int
    created_at: str
    completed_at: str | None = None
    actual_minutes: int | None = None

    def days_until_due(self, today: date | None = None) -> int:
        """Return signed days remaining until due_date (negative means Overdue)."""
        reference_today = today or date.today()
        return (date.fromisoformat(self.due_date) - reference_today).days

    def is_overdue(self, today: date | None = None) -> bool:
        """Return True if the Task is incomplete and past its due date."""
        return self.status != "Completed" and self.days_until_due(today) < 0

    def effective_priority(self, today: date | None = None) -> str:
        """Compute Effective Priority using Base Priority and deadline proximity."""
        if self.status == "Completed":
            return self.base_priority

        days_left = self.days_until_due(today)
        if days_left < 0:
            return "Critical"
        if 0 <= days_left <= 2:
            current_index = PRIORITIES.index(self.base_priority)
            escalated_index = min(current_index + 1, len(PRIORITIES) - 1)
            return PRIORITIES[escalated_index]
        return self.base_priority

    def is_on_time(self) -> bool | None:
        """Return True for On-Time Completion, False for Late Completion, or None if open."""
        if self.status != "Completed" or self.completed_at is None:
            return None
        return date.fromisoformat(self.completed_at) <= date.fromisoformat(self.due_date)

    def to_dict(self) -> dict[str, Any]:
        """Serialize this Task into a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "base_priority": self.base_priority,
            "due_date": self.due_date,
            "status": self.status,
            "estimated_minutes": self.estimated_minutes,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "actual_minutes": self.actual_minutes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        """Validate a dictionary and reconstruct a Task instance."""
        if not isinstance(data, dict):
            raise ValidationError("Task record must be a JSON object.")

        task_id = data.get("id")
        if isinstance(task_id, bool) or not isinstance(task_id, int) or task_id < 1:
            raise ValidationError("Task 'id' must be a positive integer.")

        title = validate_title(data.get("title"))
        description = validate_description(data.get("description", ""))
        category = validate_category(data.get("category"))
        base_priority = validate_priority(data.get("base_priority"))
        due_date = validate_date_str(data.get("due_date"), "due_date", allow_past=True)
        status = validate_status(data.get("status"))
        estimated_minutes = validate_effort_minutes(
            data.get("estimated_minutes"), "estimated_minutes"
        )
        created_at = validate_date_str(
            data.get("created_at"), "created_at", allow_past=True
        )

        raw_completed_at = data.get("completed_at")
        raw_actual_minutes = data.get("actual_minutes")

        if status == "Completed":
            completed_at = validate_date_str(
                raw_completed_at, "completed_at", allow_past=True
            )
            actual_minutes = validate_effort_minutes(
                raw_actual_minutes, "actual_minutes"
            )
        else:
            if raw_completed_at is not None or raw_actual_minutes is not None:
                raise ValidationError(
                    "Incomplete tasks cannot have 'completed_at' or 'actual_minutes'."
                )
            completed_at = None
            actual_minutes = None

        return cls(
            id=task_id,
            title=title,
            description=description,
            category=category,
            base_priority=base_priority,
            due_date=due_date,
            status=status,
            estimated_minutes=estimated_minutes,
            created_at=created_at,
            completed_at=completed_at,
            actual_minutes=actual_minutes,
        )
