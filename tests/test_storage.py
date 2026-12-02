"""Tests for atomic JSON storage, corrupt-file recovery, and CSV export."""

import csv
import json
from datetime import date
from pathlib import Path

import pytest

from cadence.exceptions import StorageError
from cadence.models import Task
from cadence.storage import JsonTaskStorage

TODAY = date(2026, 12, 2)


def _sample_task(task_id: int = 1) -> Task:
    return Task(
        id=task_id,
        title="Practice Pandas",
        description="Groupby exercises",
        category="Coding",
        base_priority="Medium",
        due_date="2026-12-03",
        status="Pending",
        estimated_minutes=45,
        created_at="2026-12-01",
    )


def test_missing_file_returns_empty_store(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "missing.json")
    tasks, next_id = storage.load()
    assert tasks == []
    assert next_id == 1


def test_atomic_save_and_reload(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "tasks.json")
    storage.save([_sample_task(1)], next_id=2)
    tasks, next_id = storage.load()
    assert len(tasks) == 1
    assert tasks[0].title == "Practice Pandas"
    assert next_id == 2


def test_ensure_initialized_seeds_from_sample(tmp_path: Path) -> None:
    sample_file = tmp_path / "sample.json"
    sample_storage = JsonTaskStorage(sample_file)
    sample_storage.save([_sample_task(1), _sample_task(2)], next_id=3)

    live_file = tmp_path / "live.json"
    live_storage = JsonTaskStorage(live_file, sample_path=sample_file)
    assert live_storage.ensure_initialized() is True
    assert live_storage.ensure_initialized() is False

    tasks, next_id = live_storage.load()
    assert len(tasks) == 2
    assert next_id == 3


def test_corrupt_json_raises_storage_error_and_backup_recovers(tmp_path: Path) -> None:
    file_path = tmp_path / "tasks.json"
    file_path.write_text("{not valid json", encoding="utf-8")
    storage = JsonTaskStorage(file_path)

    with pytest.raises(StorageError):
        storage.load()

    backup_path = storage.backup_corrupt_file()
    assert backup_path.name == "tasks.json.bak"
    assert backup_path.read_text(encoding="utf-8") == "{not valid json"

    tasks, next_id = storage.load()
    assert tasks == []
    assert next_id == 1


def test_duplicate_task_ids_raise_storage_error(tmp_path: Path) -> None:
    file_path = tmp_path / "tasks.json"
    payload = {
        "next_id": 5,
        "tasks": [_sample_task(1).to_dict(), _sample_task(1).to_dict()],
    }
    file_path.write_text(json.dumps(payload), encoding="utf-8")
    storage = JsonTaskStorage(file_path)

    with pytest.raises(StorageError, match="Duplicate task ID"):
        storage.load()


def test_export_to_csv_includes_computed_columns(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "tasks.json")
    task = _sample_task(1)
    csv_path = storage.export_to_csv([task], tmp_path / "export.csv", today=TODAY)

    assert csv_path.exists()
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 1
    assert rows[0]["title"] == "Practice Pandas"
    assert rows[0]["base_priority"] == "Medium"
    assert rows[0]["effective_priority"] == "High"
    assert rows[0]["is_overdue"] == "False"
