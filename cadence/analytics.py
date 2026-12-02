"""Pandas-based productivity analysis and automated insight generation for Cadence."""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from cadence.models import CATEGORIES, PRIORITIES, STATUSES, Task

DATAFRAME_COLUMNS = [
    "id",
    "title",
    "category",
    "base_priority",
    "effective_priority",
    "status",
    "due_date",
    "created_at",
    "completed_at",
    "estimated_minutes",
    "actual_minutes",
    "is_overdue",
    "is_on_time",
]


def tasks_to_dataframe(tasks: list[Task], today: date | None = None) -> pd.DataFrame:
    """Convert a list of Task objects into a typed Pandas DataFrame."""
    if not tasks:
        return pd.DataFrame(columns=DATAFRAME_COLUMNS)

    rows = []
    for task in tasks:
        rows.append(
            {
                "id": task.id,
                "title": task.title,
                "category": task.category,
                "base_priority": task.base_priority,
                "effective_priority": task.effective_priority(today),
                "status": task.status,
                "due_date": task.due_date,
                "created_at": task.created_at,
                "completed_at": task.completed_at,
                "estimated_minutes": task.estimated_minutes,
                "actual_minutes": task.actual_minutes,
                "is_overdue": task.is_overdue(today),
                "is_on_time": task.is_on_time(),
            }
        )

    df = pd.DataFrame(rows, columns=DATAFRAME_COLUMNS)
    df["due_date"] = pd.to_datetime(df["due_date"])
    df["created_at"] = pd.to_datetime(df["created_at"])
    df["completed_at"] = pd.to_datetime(df["completed_at"])
    df["estimated_minutes"] = pd.to_numeric(df["estimated_minutes"], errors="coerce")
    df["actual_minutes"] = pd.to_numeric(df["actual_minutes"], errors="coerce")
    return df


def _build_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize task counts, completion rates, and effort hours per Category."""
    rows = []
    for cat in CATEGORIES:
        sub = df[df["category"] == cat]
        total = int(len(sub))
        completed_sub = sub[sub["status"] == "Completed"]
        completed = int(len(completed_sub))
        in_progress = int((sub["status"] == "In Progress").sum())
        pending = int((sub["status"] == "Pending").sum())
        overdue = int(sub["is_overdue"].sum())
        completion_rate = round((completed / total) * 100.0, 1) if total > 0 else 0.0
        est_hours = round(float(completed_sub["estimated_minutes"].sum()) / 60.0, 2)
        act_hours = round(float(completed_sub["actual_minutes"].fillna(0).sum()) / 60.0, 2)
        rows.append(
            {
                "category": cat,
                "total": total,
                "completed": completed,
                "in_progress": in_progress,
                "pending": pending,
                "overdue": overdue,
                "completion_rate": completion_rate,
                "estimated_hours": est_hours,
                "actual_hours": act_hours,
            }
        )
    return pd.DataFrame(rows)


def _build_priority_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize completion and on-time vs. late delivery across Base Priorities."""
    rows = []
    for prio in PRIORITIES:
        sub = df[df["base_priority"] == prio]
        total = int(len(sub))
        completed_sub = sub[sub["status"] == "Completed"]
        completed = int(len(completed_sub))
        on_time = int((completed_sub["is_on_time"] == True).sum())  # noqa: E712
        late = int((completed_sub["is_on_time"] == False).sum())  # noqa: E712
        on_time_rate = round((on_time / completed) * 100.0, 1) if completed > 0 else 0.0
        rows.append(
            {
                "base_priority": prio,
                "total": total,
                "completed": completed,
                "on_time": on_time,
                "late": late,
                "on_time_rate": on_time_rate,
            }
        )
    return pd.DataFrame(rows)


def _build_weekly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Group tasks created and tasks completed by ISO week start (Monday)."""
    created_weeks = (
        df["created_at"]
        .dropna()
        .dt.to_period("W-SUN")
        .apply(lambda period: period.start_time.strftime("%Y-%m-%d"))
        .value_counts()
    )
    completed_weeks = (
        df["completed_at"]
        .dropna()
        .dt.to_period("W-SUN")
        .apply(lambda period: period.start_time.strftime("%Y-%m-%d"))
        .value_counts()
    )

    all_weeks = sorted(set(created_weeks.index).union(set(completed_weeks.index)))
    rows = [
        {
            "week": week,
            "created": int(created_weeks.get(week, 0)),
            "completed": int(completed_weeks.get(week, 0)),
        }
        for week in all_weeks
    ]
    return pd.DataFrame(rows, columns=["week", "created", "completed"])


def _generate_insights(
    total_tasks: int,
    completed_count: int,
    overdue_count: int,
    completion_rate: float,
    on_time_rate: float | None,
    effort_ratio: float | None,
    peak_day: str | None,
    category_summary: pd.DataFrame,
) -> list[str]:
    """Generate 3 to 5 clear, data-driven productivity insights."""
    if total_tasks == 0:
        return ["No tasks recorded yet. Add tasks or load the sample dataset to see insights."]

    insights: list[str] = []
    if completed_count == 0:
        insights.append(
            f"You have {total_tasks} open task(s) and 0 completed so far. Complete a task to unlock timeliness and effort trends."
        )
        if overdue_count > 0:
            insights.append(
                f"Immediate focus needed: {overdue_count} task(s) are currently Overdue."
            )
        return insights

    # 1. Overall completion & on-time delivery
    if on_time_rate is not None:
        insights.append(
            f"Overall completion rate is {completion_rate:.1f}% ({completed_count}/{total_tasks} tasks), "
            f"with {on_time_rate:.1f}% of completed tasks finished on or before their due date."
        )

    # 2. Strongest & weakest category by completion rate (among categories with tasks)
    active_cats = category_summary[category_summary["total"] > 0]
    if len(active_cats) >= 2:
        best = active_cats.sort_values(
            by=["completion_rate", "completed"], ascending=[False, False]
        ).iloc[0]
        weakest = active_cats.sort_values(
            by=["completion_rate", "total"], ascending=[True, False]
        ).iloc[0]
        insights.append(
            f"Strongest category is {best['category']} ({best['completion_rate']:.1f}% completed), "
            f"while {weakest['category']} trails at {weakest['completion_rate']:.1f}%."
        )

    # 3. Effort estimation tendency
    if effort_ratio is not None:
        diff_pct = abs(effort_ratio - 1.0) * 100.0
        if effort_ratio > 1.05:
            insights.append(
                f"Tasks take about {diff_pct:.1f}% longer than estimated ({effort_ratio:.2f}x); "
                "consider adding a small buffer to Coding and Project estimates."
            )
        elif effort_ratio < 0.95:
            insights.append(
                f"Tasks finish about {diff_pct:.1f}% faster than estimated ({effort_ratio:.2f}x), "
                "showing conservative time estimates."
            )
        else:
            insights.append(
                f"Time planning is well calibrated: actual effort is within {diff_pct:.1f}% of estimates ({effort_ratio:.2f}x)."
            )

    # 4. Peak productivity day
    if peak_day is not None:
        insights.append(
            f"Peak productivity weekday is {peak_day}, recording the highest number of completed tasks."
        )

    # 5. Overdue attention alert
    if overdue_count > 0:
        overdue_cats = active_cats[active_cats["overdue"] > 0]["category"].tolist()
        cat_text = ", ".join(overdue_cats)
        insights.append(
            f"Attention required: {overdue_count} open task(s) are Overdue (categories: {cat_text})."
        )
    else:
        insights.append("Great pacing: zero open tasks are currently Overdue.")

    return insights


def analyze_productivity(tasks: list[Task], today: date | None = None) -> dict[str, Any]:
    """Compute a complete Productivity Summary dictionary using Pandas."""
    df = tasks_to_dataframe(tasks, today=today)
    total_tasks = int(len(df))

    if total_tasks == 0:
        return {
            "is_empty": True,
            "total_tasks": 0,
            "status_counts": {s: 0 for s in STATUSES},
            "overdue_count": 0,
            "completion_rate": 0.0,
            "on_time_count": 0,
            "late_count": 0,
            "on_time_rate": None,
            "total_estimated_hours": 0.0,
            "total_actual_hours": 0.0,
            "estimation_accuracy_pct": None,
            "effort_ratio": None,
            "peak_productivity_day": None,
            "category_summary": pd.DataFrame(),
            "priority_summary": pd.DataFrame(),
            "weekly_trend": pd.DataFrame(columns=["week", "created", "completed"]),
            "insights": _generate_insights(0, 0, 0, 0.0, None, None, None, pd.DataFrame()),
        }

    status_counts = {s: int((df["status"] == s).sum()) for s in STATUSES}
    completed_df = df[df["status"] == "Completed"]
    completed_count = int(len(completed_df))
    overdue_count = int(df["is_overdue"].sum())
    completion_rate = round((completed_count / total_tasks) * 100.0, 1)

    on_time_count = int((completed_df["is_on_time"] == True).sum())  # noqa: E712
    late_count = int((completed_df["is_on_time"] == False).sum())  # noqa: E712
    on_time_rate = (
        round((on_time_count / completed_count) * 100.0, 1)
        if completed_count > 0
        else None
    )

    total_est_all_hours = round(float(df["estimated_minutes"].sum()) / 60.0, 2)
    total_actual_hours = round(
        float(completed_df["actual_minutes"].fillna(0).sum()) / 60.0, 2
    )

    completed_est_mins = float(completed_df["estimated_minutes"].sum())
    completed_act_mins = float(completed_df["actual_minutes"].fillna(0).sum())
    if completed_count > 0 and completed_est_mins > 0:
        effort_ratio = round(completed_act_mins / completed_est_mins, 2)
        accuracy = max(
            0.0,
            (1.0 - abs(completed_act_mins - completed_est_mins) / completed_est_mins) * 100.0,
        )
        estimation_accuracy_pct = round(accuracy, 1)
    else:
        effort_ratio = None
        estimation_accuracy_pct = None

    weekday_counts = completed_df["completed_at"].dropna().dt.day_name().value_counts()
    peak_day = str(weekday_counts.index[0]) if not weekday_counts.empty else None

    category_summary = _build_category_summary(df)
    priority_summary = _build_priority_summary(df)
    weekly_trend = _build_weekly_trend(df)
    insights = _generate_insights(
        total_tasks=total_tasks,
        completed_count=completed_count,
        overdue_count=overdue_count,
        completion_rate=completion_rate,
        on_time_rate=on_time_rate,
        effort_ratio=effort_ratio,
        peak_day=peak_day,
        category_summary=category_summary,
    )

    return {
        "is_empty": False,
        "total_tasks": total_tasks,
        "status_counts": status_counts,
        "overdue_count": overdue_count,
        "completion_rate": completion_rate,
        "on_time_count": on_time_count,
        "late_count": late_count,
        "on_time_rate": on_time_rate,
        "total_estimated_hours": total_est_all_hours,
        "total_actual_hours": total_actual_hours,
        "estimation_accuracy_pct": estimation_accuracy_pct,
        "effort_ratio": effort_ratio,
        "peak_productivity_day": peak_day,
        "category_summary": category_summary,
        "priority_summary": priority_summary,
        "weekly_trend": weekly_trend,
        "insights": insights,
    }


def format_productivity_report(summary: dict[str, Any]) -> str:
    """Format the Productivity Summary as a clean ASCII report for terminal output."""
    if summary["is_empty"]:
        return "\nNo tasks found to analyze. Add tasks or load sample data first."

    sc = summary["status_counts"]
    on_time_str = (
        f"{summary['on_time_rate']:.1f}% ({summary['on_time_count']} on-time, {summary['late_count']} late)"
        if summary["on_time_rate"] is not None
        else "N/A (no completed tasks yet)"
    )
    est_acc_str = (
        f"{summary['estimation_accuracy_pct']:.1f}% (Actual/Est ratio: {summary['effort_ratio']:.2f}x)"
        if summary["estimation_accuracy_pct"] is not None
        else "N/A"
    )
    peak_day_str = summary["peak_productivity_day"] or "N/A"

    lines = [
        "",
        "=" * 64,
        "  CADENCE PRODUCTIVITY SUMMARY (Pandas Analytics)",
        "=" * 64,
        f"  Total Tasks           : {summary['total_tasks']}",
        f"  Status Breakdown      : Completed={sc['Completed']}, In Progress={sc['In Progress']}, Pending={sc['Pending']}",
        f"  Overdue Open Tasks    : {summary['overdue_count']}",
        f"  Completion Rate       : {summary['completion_rate']:.1f}%",
        f"  On-Time Delivery Rate : {on_time_str}",
        f"  Logged Actual Effort  : {summary['total_actual_hours']:.2f} hrs (Total planned: {summary['total_estimated_hours']:.2f} hrs)",
        f"  Estimation Accuracy   : {est_acc_str}",
        f"  Peak Productivity Day : {peak_day_str}",
        "",
        "Category Breakdown:",
        "+------------+-------+------+------+------+--------+---------+---------+",
        "| Category   | Total | Done | Prog | Pend | Rate % | Est (h) | Act (h) |",
        "+------------+-------+------+------+------+--------+---------+---------+",
    ]

    for _, row in summary["category_summary"].iterrows():
        lines.append(
            f"| {row['category']:<10} | {int(row['total']):>5} | {int(row['completed']):>4} | "
            f"{int(row['in_progress']):>4} | {int(row['pending']):>4} | "
            f"{row['completion_rate']:>6.1f} | {row['estimated_hours']:>7.2f} | {row['actual_hours']:>7.2f} |"
        )
    lines.append("+------------+-------+------+------+------+--------+---------+---------+")

    lines.append("")
    lines.append("Key Automated Insights:")
    for idx, insight in enumerate(summary["insights"], start=1):
        lines.append(f"  {idx}. {insight}")

    return "\n".join(lines)
