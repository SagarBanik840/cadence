"""Simple plain-Python tests for valid, invalid, and boundary inputs (no pytest needed)."""

import os
import tempfile

from analytics import generate_charts, show_productivity_report
from storage import load_tasks, save_tasks
from tasks import validate_date, validate_priority, validate_status


def test_valid_inputs():
    assert validate_date("2026-12-08") == "2026-12-08"
    assert validate_priority("high") == "High"
    assert validate_priority("  medium ") == "Medium"
    assert validate_status("in progress") == "In Progress"
    assert validate_status("completed") == "Completed"
    print("[PASS] Valid date, priority, and status inputs")


def test_invalid_inputs():
    for bad_date in ("2026-02-30", "12/05/2026", "2026-2-5", "not-a-date"):
        try:
            validate_date(bad_date)
            raise AssertionError(f"Expected ValueError for date '{bad_date}'")
        except ValueError:
            pass

    for bad_prio in ("Urgent", "Critical", ""):
        try:
            validate_priority(bad_prio)
            raise AssertionError(f"Expected ValueError for priority '{bad_prio}'")
        except ValueError:
            pass

    for bad_status in ("Done", "Cancelled", ""):
        try:
            validate_status(bad_status)
            raise AssertionError(f"Expected ValueError for status '{bad_status}'")
        except ValueError:
            pass

    print("[PASS] Invalid date, priority, and status inputs rejected cleanly")


def test_storage_missing_and_corrupt_files():
    with tempfile.TemporaryDirectory() as tmp_dir:
        missing_path = os.path.join(tmp_dir, "missing.csv")
        assert load_tasks(missing_path) == []

        csv_path = os.path.join(tmp_dir, "tasks.csv")
        sample = [
            {
                "id": 1,
                "task": "Valid Task",
                "description": "Test CSV save",
                "category": "Academic",
                "priority": "High",
                "due_date": "2026-12-10",
                "status": "Completed",
                "completion_date": "2026-12-07",
            }
        ]
        save_tasks(sample, csv_path)
        loaded = load_tasks(csv_path)
        assert len(loaded) == 1 and loaded[0]["task"] == "Valid Task"

        # Append one invalid/corrupt row and confirm valid row still loads safely
        with open(csv_path, "a", encoding="utf-8") as file:
            file.write("bad_id,Broken Task,desc,Academic,WrongPrio,bad-date,Pending,\n")
        recovered = load_tasks(csv_path)
        assert len(recovered) == 1 and recovered[0]["id"] == 1

    print("[PASS] Missing file, CSV round-trip, and corrupt row skipping")


def test_analytics_boundaries():
    with tempfile.TemporaryDirectory() as tmp_dir:
        empty_csv = os.path.join(tmp_dir, "empty.csv")
        save_tasks([], empty_csv)
        assert show_productivity_report(empty_csv) is None
        assert generate_charts(empty_csv, os.path.join(tmp_dir, "charts_empty")) == []

        # 0 completed tasks -> generates 3 charts and skips trend line chart cleanly
        open_csv = os.path.join(tmp_dir, "open_only.csv")
        save_tasks(
            [
                {
                    "id": 1,
                    "task": "Open Assignment",
                    "description": "",
                    "category": "Academic",
                    "priority": "Medium",
                    "due_date": "2026-12-10",
                    "status": "Pending",
                    "completion_date": "",
                }
            ],
            open_csv,
        )
        report = show_productivity_report(open_csv)
        assert report is not None and report["completion_rate"] == 0.0
        charts = generate_charts(open_csv, os.path.join(tmp_dir, "charts_open"))
        assert len(charts) == 3

    # Full 15-task sample dataset generates all 4 charts
    with tempfile.TemporaryDirectory() as tmp_charts:
        report = show_productivity_report("data/tasks.csv")
        assert report is not None and report["total"] == 15
        charts = generate_charts("data/tasks.csv", tmp_charts)
        assert len(charts) == 4

    print("[PASS] Empty dataset, 0-completed boundary, and full 15-task analytics/charts")


def main():
    test_valid_inputs()
    test_invalid_inputs()
    test_storage_missing_and_corrupt_files()
    test_analytics_boundaries()
    print("\nAll 4 test groups passed!")


if __name__ == "__main__":
    main()
