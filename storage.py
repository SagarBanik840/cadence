"""CSV file handling functions for storing and loading tasks."""

import csv
import os
from datetime import datetime

FILE_PATH = "data/tasks.csv"
FIELDS = [
    "id",
    "task",
    "description",
    "category",
    "priority",
    "due_date",
    "status",
    "completion_date",
]
VALID_PRIORITIES = ("High", "Medium", "Low")
VALID_STATUSES = ("Pending", "In Progress", "Completed")


def is_valid_date(date_text):
    """Return True if date_text matches YYYY-MM-DD."""
    try:
        datetime.strptime(date_text.strip(), "%Y-%m-%d")
        return len(date_text.strip()) == 10
    except ValueError:
        return False


def load_tasks(filepath=FILE_PATH):
    """Load valid task dictionaries from a CSV file."""
    tasks = []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row_num, row in enumerate(reader, start=2):
                try:
                    task_id = int(row["id"])
                    title = row["task"].strip()
                    priority = row["priority"].strip().title()
                    status = row["status"].strip().title()
                    due_date = row["due_date"].strip()
                    completion_date = row.get("completion_date", "").strip()

                    if not title or priority not in VALID_PRIORITIES or status not in VALID_STATUSES:
                        raise ValueError("Invalid task field")
                    if not is_valid_date(due_date):
                        raise ValueError("Invalid due date")
                    if completion_date and not is_valid_date(completion_date):
                        raise ValueError("Invalid completion date")

                    tasks.append(
                        {
                            "id": task_id,
                            "task": title,
                            "description": row.get("description", "").strip(),
                            "category": row.get("category", "").strip().title() or "General",
                            "priority": priority,
                            "due_date": due_date,
                            "status": status,
                            "completion_date": completion_date,
                        }
                    )
                except (ValueError, KeyError, TypeError):
                    print(f"Warning: Skipping invalid record at row {row_num}.")
    except FileNotFoundError:
        print("Task file not found. Starting with an empty task list.")
    except OSError as error:
        print(f"Error reading file: {error}")
    return tasks


def save_tasks(tasks, filepath=FILE_PATH):
    """Save the list of task dictionaries to a CSV file."""
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(tasks)
    except OSError as error:
        print(f"Error saving tasks: {error}")
