"""Matplotlib chart generation for Cadence productivity visualizations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Clean, minimal visual palette
COLOR_NAVY = "#1E3A5F"
COLOR_TEAL = "#2A9D8F"
COLOR_AMBER = "#E9C46A"
COLOR_SLATE = "#8D99AE"
COLOR_CORAL = "#E76F51"


def _apply_clean_axes(ax: plt.Axes) -> None:
    """Apply subtle gridlines and remove cluttered top/right borders."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#999999")
    ax.set_axisbelow(True)


def _plot_weekly_trend(summary: dict[str, Any], output_path: Path) -> Path:
    """Chart 1: Weekly Tasks Created vs. Tasks Completed."""
    trend = summary["weekly_trend"]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))

    x = np.arange(len(trend))
    weeks = trend["week"].tolist()
    created = trend["created"].tolist()
    completed = trend["completed"].tolist()

    ax.plot(
        x,
        created,
        marker="o",
        linewidth=2.2,
        color=COLOR_NAVY,
        label="Tasks Created",
    )
    ax.plot(
        x,
        completed,
        marker="s",
        linewidth=2.2,
        color=COLOR_TEAL,
        label="Tasks Completed",
    )

    for idx, (c_val, d_val) in enumerate(zip(created, completed)):
        ax.annotate(
            str(c_val),
            (idx, c_val),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=8.5,
            color=COLOR_NAVY,
        )
        ax.annotate(
            str(d_val),
            (idx, d_val),
            textcoords="offset points",
            xytext=(0, -14),
            ha="center",
            fontsize=8.5,
            color=COLOR_TEAL,
        )

    ax.set_title("Weekly Task Creation vs. Completion Trend", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlabel("Week Starting (Monday)", fontsize=10)
    ax.set_ylabel("Number of Tasks", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(weeks, rotation=25, ha="right", fontsize=8.5)
    max_y = max(max(created, default=1), max(completed, default=1))
    ax.set_ylim(0, max_y + 2.5)
    _apply_clean_axes(ax)
    ax.legend(frameon=False, loc="upper left")

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def _plot_category_breakdown(summary: dict[str, Any], output_path: Path) -> Path:
    """Chart 2: Stacked bar chart of Task Status Breakdown by Category."""
    cat_df = summary["category_summary"]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))

    categories = cat_df["category"].tolist()
    completed = cat_df["completed"].to_numpy()
    in_progress = cat_df["in_progress"].to_numpy()
    pending = cat_df["pending"].to_numpy()
    totals = cat_df["total"].to_numpy()
    rates = cat_df["completion_rate"].tolist()

    x = np.arange(len(categories))
    width = 0.55

    ax.bar(x, completed, width, label="Completed", color=COLOR_TEAL)
    ax.bar(x, in_progress, width, bottom=completed, label="In Progress", color=COLOR_AMBER)
    ax.bar(
        x,
        pending,
        width,
        bottom=completed + in_progress,
        label="Pending",
        color=COLOR_SLATE,
    )

    for idx, (total, rate) in enumerate(zip(totals, rates)):
        if total > 0:
            ax.text(
                idx,
                total + 0.25,
                f"{int(total)} ({rate:.0f}%)",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color="#333333",
            )

    ax.set_title("Task Status Breakdown & Completion Rate by Category", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlabel("Category", fontsize=10)
    ax.set_ylabel("Number of Tasks", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9.5)
    ax.set_ylim(0, max(int(totals.max()), 1) + 2.2)
    _apply_clean_axes(ax)
    ax.legend(frameon=False, loc="upper right")

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def _plot_priority_timeliness(summary: dict[str, Any], output_path: Path) -> Path:
    """Chart 3: Grouped bar chart of On-Time vs. Late Completions by Base Priority."""
    prio_df = summary["priority_summary"]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))

    priorities = prio_df["base_priority"].tolist()
    on_time = prio_df["on_time"].to_numpy()
    late = prio_df["late"].to_numpy()

    x = np.arange(len(priorities))
    width = 0.35

    bars_on = ax.bar(x - width / 2, on_time, width, label="On-Time Completion", color=COLOR_TEAL)
    bars_late = ax.bar(x + width / 2, late, width, label="Late Completion", color=COLOR_CORAL)

    for bar in list(bars_on) + list(bars_late):
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.15,
            str(int(height)),
            ha="center",
            va="bottom",
            fontsize=8.5,
            color="#333333",
        )

    ax.set_title("On-Time vs. Late Completions by Base Priority", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlabel("Base Priority", fontsize=10)
    ax.set_ylabel("Completed Tasks", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(priorities, fontsize=9.5)
    max_val = max(int(on_time.max()), int(late.max()), 1)
    ax.set_ylim(0, max_val + 2.0)
    _apply_clean_axes(ax)
    ax.legend(frameon=False, loc="upper right")

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def _plot_effort_comparison(summary: dict[str, Any], output_path: Path) -> Path:
    """Chart 4: Grouped bar chart of Estimated vs. Actual Effort (Hours) by Category."""
    cat_df = summary["category_summary"]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))

    categories = cat_df["category"].tolist()
    est_hours = cat_df["estimated_hours"].to_numpy()
    act_hours = cat_df["actual_hours"].to_numpy()

    x = np.arange(len(categories))
    width = 0.36

    bars_est = ax.bar(x - width / 2, est_hours, width, label="Estimated Effort (hrs)", color=COLOR_NAVY)
    bars_act = ax.bar(x + width / 2, act_hours, width, label="Actual Effort (hrs)", color=COLOR_AMBER)

    for bar in list(bars_est) + list(bars_act):
        height = bar.get_height()
        if height > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height + 0.12,
                f"{height:.1f}h",
                ha="center",
                va="bottom",
                fontsize=8,
                color="#333333",
            )

    ax.set_title("Estimated vs. Actual Effort (Completed Tasks by Category)", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlabel("Category", fontsize=10)
    ax.set_ylabel("Effort (Hours)", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9.5)
    max_val = max(float(est_hours.max()), float(act_hours.max()), 1.0)
    ax.set_ylim(0, max_val + 1.8)
    _apply_clean_axes(ax)
    ax.legend(frameon=False, loc="upper right")

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return output_path


def generate_all_charts(summary: dict[str, Any], output_dir: Path) -> list[Path]:
    """Generate all applicable productivity charts and return saved file paths."""
    if summary.get("is_empty", True):
        return []

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    generated: list[Path] = []
    if not summary["weekly_trend"].empty:
        generated.append(
            _plot_weekly_trend(summary, destination / "01_weekly_completion_trend.png")
        )
    if not summary["category_summary"].empty:
        generated.append(
            _plot_category_breakdown(summary, destination / "02_category_status_breakdown.png")
        )

    completed_count = summary["status_counts"].get("Completed", 0)
    if completed_count > 0:
        generated.append(
            _plot_priority_timeliness(summary, destination / "03_priority_ontime_vs_late.png")
        )
        generated.append(
            _plot_effort_comparison(summary, destination / "04_effort_estimated_vs_actual.png")
        )

    return generated
