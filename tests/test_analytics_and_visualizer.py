"""Tests for Phase 3 Pandas productivity analytics and Matplotlib chart generation."""

from datetime import date
from pathlib import Path

from cadence.analytics import analyze_productivity, format_productivity_report
from cadence.models import Task
from cadence.storage import JsonTaskStorage
from cadence.visualizer import generate_all_charts

TODAY = date(2026, 12, 2)
SAMPLE_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_tasks.json"


def test_empty_dataset_boundary(tmp_path: Path) -> None:
    summary = analyze_productivity([], today=TODAY)
    assert summary["is_empty"] is True
    assert summary["total_tasks"] == 0
    assert summary["completion_rate"] == 0.0
    assert summary["on_time_rate"] is None
    assert "No tasks found" in format_productivity_report(summary)

    charts = generate_all_charts(summary, tmp_path / "charts")
    assert charts == []


def test_zero_completed_tasks_boundary(tmp_path: Path) -> None:
    tasks = [
        Task(
            id=1,
            title="Open Coding Task",
            description="",
            category="Coding",
            base_priority="High",
            due_date="2026-11-30",
            status="Pending",
            estimated_minutes=60,
            created_at="2026-11-28",
        ),
        Task(
            id=2,
            title="Open Academic Task",
            description="",
            category="Academic",
            base_priority="Medium",
            due_date="2026-12-05",
            status="In Progress",
            estimated_minutes=45,
            created_at="2026-12-01",
        ),
    ]
    summary = analyze_productivity(tasks, today=TODAY)
    assert summary["is_empty"] is False
    assert summary["completion_rate"] == 0.0
    assert summary["on_time_rate"] is None
    assert summary["overdue_count"] == 1
    assert summary["peak_productivity_day"] is None

    charts = generate_all_charts(summary, tmp_path / "charts")
    assert len(charts) == 2
    assert all(p.exists() and p.stat().st_size > 0 for p in charts)


def test_controlled_kpi_calculations() -> None:
    tasks = [
        Task(
            id=1,
            title="On-time task",
            description="",
            category="Coding",
            base_priority="High",
            due_date="2026-11-26",
            status="Completed",
            estimated_minutes=60,
            created_at="2026-11-24",
            completed_at="2026-11-25",  # Wednesday
            actual_minutes=60,
        ),
        Task(
            id=2,
            title="Late task",
            description="",
            category="Project",
            base_priority="Medium",
            due_date="2026-11-24",
            status="Completed",
            estimated_minutes=60,
            created_at="2026-11-22",
            completed_at="2026-11-25",  # Wednesday
            actual_minutes=90,
        ),
        Task(
            id=3,
            title="Overdue open task",
            description="",
            category="Academic",
            base_priority="Low",
            due_date="2026-11-30",
            status="Pending",
            estimated_minutes=30,
            created_at="2026-11-27",
        ),
    ]
    summary = analyze_productivity(tasks, today=TODAY)
    assert summary["total_tasks"] == 3
    assert summary["completion_rate"] == 66.7
    assert summary["on_time_count"] == 1
    assert summary["late_count"] == 1
    assert summary["on_time_rate"] == 50.0
    assert summary["overdue_count"] == 1
    assert summary["peak_productivity_day"] == "Wednesday"
    assert summary["effort_ratio"] == 1.25
    assert summary["estimation_accuracy_pct"] == 75.0


def test_sample_dataset_analytics_and_all_four_charts(tmp_path: Path) -> None:
    tasks, _ = JsonTaskStorage(SAMPLE_FILE).load()
    summary = analyze_productivity(tasks, today=TODAY)

    assert summary["total_tasks"] == 40
    assert summary["status_counts"]["Completed"] == 26
    assert summary["overdue_count"] == 4
    assert summary["completion_rate"] == 65.0
    assert len(summary["insights"]) >= 3

    charts = generate_all_charts(summary, tmp_path / "charts")
    assert len(charts) == 4
    for chart_path in charts:
        assert chart_path.exists()
        assert chart_path.stat().st_size > 5000
