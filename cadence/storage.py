"""Atomic JSON storage, corrupt-file recovery, and CSV export for Cadence."""

from __future__ import annotations

import csv
import json
import os
import shutil
import tempfile
from datetime import date
from pathlib import Path

from cadence.exceptions import StorageError, ValidationError
from cadence.models import Task

CSV_COLUMNS = [
    "id",
    "title",
    "description",
    "category",
    "base_priority",
    "effective_priority",
    "due_date",
    "status",
    "is_overdue",
    "estimated_minutes",
    "actual_minutes",
    "created_at",
    "completed_at",
]


class JsonTaskStorage:
    """Persists Task records and the monotonic next_id counter in a JSON file."""

    def __init__(self, file_path: Path, sample_path: Path | None = None) -> None:
        self.file_path = Path(file_path)
        self.sample_path = Path(sample_path) if sample_path is not None else None

    def ensure_initialized(self) -> bool:
        """Create the live storage file on first run, seeding from sample data if available.

        Returns True if seeded from sample_path, False if already present or created empty.
        """
        if self.file_path.exists():
            return False

        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if self.sample_path is not None and self.sample_path.exists():
            self.reset_to_sample()
            return True

        self.save([], next_id=1)
        return False

    def load(self) -> tuple[list[Task], int]:
        """Load and validate all Tasks along with next_id from disk."""
        if not self.file_path.exists():
            return [], 1

        try:
            raw_text = self.file_path.read_text(encoding="utf-8")
            payload = json.loads(raw_text)
        except OSError as exc:
            raise StorageError(f"Could not read storage file '{self.file_path}': {exc}") from exc
        except json.JSONDecodeError as exc:
            raise StorageError(
                f"Storage file '{self.file_path}' contains invalid JSON: {exc}"
            ) from exc

        if not isinstance(payload, dict):
            raise StorageError("Storage file root must be a JSON object.")

        raw_tasks = payload.get("tasks")
        raw_next_id = payload.get("next_id")

        if not isinstance(raw_tasks, list):
            raise StorageError("Storage file must contain a 'tasks' list.")
        if isinstance(raw_next_id, bool) or not isinstance(raw_next_id, int) or raw_next_id < 1:
            raise StorageError("Storage file must contain a positive integer 'next_id'.")

        tasks: list[Task] = []
        seen_ids: set[int] = set()
        for index, item in enumerate(raw_tasks):
            try:
                task = Task.from_dict(item)
            except ValidationError as exc:
                raise StorageError(f"Invalid task record at index {index}: {exc}") from exc

            if task.id in seen_ids:
                raise StorageError(f"Duplicate task ID {task.id} found in storage.")
            seen_ids.add(task.id)
            tasks.append(task)

        min_next_id = max(seen_ids, default=0) + 1
        next_id = max(raw_next_id, min_next_id)
        return tasks, next_id

    def save(self, tasks: list[Task], next_id: int) -> None:
        """Atomically write Tasks and next_id to disk using a temporary file and os.replace."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "next_id": next_id,
            "tasks": [task.to_dict() for task in tasks],
        }

        tmp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                prefix=".cadence_tmp_",
                suffix=".json",
                delete=False,
            ) as tmp_file:
                tmp_path = tmp_file.name
                json.dump(payload, tmp_file, indent=2)
                tmp_file.write("\n")
                tmp_file.flush()
                os.fsync(tmp_file.fileno())

            os.replace(tmp_path, self.file_path)
        except OSError as exc:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise StorageError(f"Could not save storage file '{self.file_path}': {exc}") from exc

    def backup_corrupt_file(self) -> Path:
        """Back up a corrupted storage file to <filename>.bak and initialize an empty store."""
        backup_path = self.file_path.with_name(self.file_path.name + ".bak")
        try:
            if self.file_path.exists():
                shutil.copy2(self.file_path, backup_path)
            self.save([], next_id=1)
        except OSError as exc:
            raise StorageError(f"Could not back up corrupt file: {exc}") from exc
        return backup_path

    def reset_to_sample(self) -> int:
        """Validate sample_path and copy its tasks atomically into the live file."""
        if self.sample_path is None or not self.sample_path.exists():
            raise StorageError("Sample dataset file was not found.")

        sample_storage = JsonTaskStorage(self.sample_path)
        tasks, next_id = sample_storage.load()
        self.save(tasks, next_id)
        return len(tasks)

    def export_to_csv(
        self,
        tasks: list[Task],
        export_path: Path,
        today: date | None = None,
    ) -> Path:
        """Export Tasks (including computed Effective Priority and Overdue flag) to CSV."""
        destination = Path(export_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with destination.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
                writer.writeheader()
                for task in tasks:
                    row = task.to_dict()
                    row["effective_priority"] = task.effective_priority(today)
                    row["is_overdue"] = task.is_overdue(today)
                    writer.writerow(row)
        except OSError as exc:
            raise StorageError(f"Could not export CSV to '{destination}': {exc}") from exc
        return destination
