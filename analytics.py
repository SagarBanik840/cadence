"""Pandas productivity report and Matplotlib chart generation functions."""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from storage import FILE_PATH, VALID_PRIORITIES, VALID_STATUSES


def load_dataframe(filepath=FILE_PATH):
    """Load valid task records into a Pandas DataFrame."""
    try:
        df = pd.read_csv(filepath, dtype=str).fillna("")
    except FileNotFoundError:
        print("Task file not found. Add tasks first to run analysis.")
        return None
    except pd.errors.EmptyDataError:
        print("Task file is empty.")
        return None
    except OSError as error:
        print(f"Error loading data: {error}")
        return None

    if df.empty:
        return df

    df["task"] = df["task"].str.strip()
    df["category"] = df["category"].str.strip().str.title()
    df["priority"] = df["priority"].str.strip().str.title()
    df["status"] = df["status"].str.strip().str.title()
    df["completion_date"] = df["completion_date"].str.strip()

    valid_mask = (
        (df["task"] != "")
        & df["priority"].isin(VALID_PRIORITIES)
        & df["status"].isin(VALID_STATUSES)
    )
    return df[valid_mask].copy()


def show_productivity_report(filepath=FILE_PATH):
    """Analyze tasks using Pandas and print a clean productivity report."""
    df = load_dataframe(filepath)
    if df is None or df.empty:
        print("\nNo valid tasks available to generate a productivity report.")
        return None

    total = len(df)
    status_counts = df["status"].value_counts()
    completed = int(status_counts.get("Completed", 0))
    pending = int(status_counts.get("Pending", 0))
    in_progress = int(status_counts.get("In Progress", 0))
    completion_rate = (completed / total) * 100

    print("\n========= PRODUCTIVITY REPORT =========")
    print(f"Total Tasks     : {total}")
    print(f"Completed Tasks : {completed}")
    print(f"Pending Tasks   : {pending}")
    print(f"In Progress     : {in_progress}")
    print(f"Completion Rate : {completion_rate:.1f}%")

    print("\nCategory-wise Tasks (Total / Completed):")
    category_totals = df["category"].value_counts()
    category_done = df[df["status"] == "Completed"]["category"].value_counts()
    for category, count in category_totals.items():
        done_count = int(category_done.get(category, 0))
        print(f"  {category:<12}: {int(count)} total ({done_count} completed)")

    print("\nPriority-wise Distribution:")
    priority_counts = df["priority"].value_counts()
    for priority in VALID_PRIORITIES:
        print(f"  {priority:<12}: {int(priority_counts.get(priority, 0))}")
    print("=======================================")

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "in_progress": in_progress,
        "completion_rate": completion_rate,
    }


def generate_charts(filepath=FILE_PATH, output_dir="charts"):
    """Generate the 4 brief-specified Matplotlib charts and save as PNG files."""
    df = load_dataframe(filepath)
    if df is None or df.empty:
        print("\nNo valid tasks available to generate charts.")
        return []

    os.makedirs(output_dir, exist_ok=True)
    saved_files = []

    # 1. Pie chart: Completed vs Pending (vs In Progress)
    status_counts = df["status"].value_counts()
    labels = []
    values = []
    colors = []
    color_map = {"Completed": "#2A9D8F", "Pending": "#E76F51", "In Progress": "#E9C46A"}
    for status in VALID_STATUSES:
        count = int(status_counts.get(status, 0))
        if count > 0:
            labels.append(f"{status} ({count})")
            values.append(count)
            colors.append(color_map[status])

    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=140, colors=colors)
    ax.set_title("Task Status Distribution (Completed vs Pending)", fontweight="bold")
    pie_path = os.path.join(output_dir, "status_pie_chart.png")
    fig.tight_layout()
    fig.savefig(pie_path, dpi=150)
    plt.close(fig)
    saved_files.append(pie_path)

    # 2. Bar chart: Tasks in different categories
    cat_counts = df["category"].value_counts()
    fig, ax = plt.subplots(figsize=(6.8, 4.4))
    bars = ax.bar(cat_counts.index, cat_counts.values, color="#264653", width=0.55)
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 0.15, str(int(height)), ha="center")
    ax.set_title("Tasks by Category", fontweight="bold")
    ax.set_xlabel("Category")
    ax.set_ylabel("Number of Tasks")
    ax.set_ylim(0, max(cat_counts.values) + 1.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    cat_path = os.path.join(output_dir, "category_bar_chart.png")
    fig.tight_layout()
    fig.savefig(cat_path, dpi=150)
    plt.close(fig)
    saved_files.append(cat_path)

    # 3. Bar chart: High, Medium, and Low priority tasks
    prio_counts = df["priority"].value_counts()
    prio_values = [int(prio_counts.get(p, 0)) for p in VALID_PRIORITIES]
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    bars = ax.bar(VALID_PRIORITIES, prio_values, color=["#E76F51", "#E9C46A", "#2A9D8F"], width=0.5)
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 0.15, str(int(height)), ha="center")
    ax.set_title("Tasks by Priority Level", fontweight="bold")
    ax.set_xlabel("Priority")
    ax.set_ylabel("Number of Tasks")
    ax.set_ylim(0, max(prio_values, default=1) + 1.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    prio_path = os.path.join(output_dir, "priority_bar_chart.png")
    fig.tight_layout()
    fig.savefig(prio_path, dpi=150)
    plt.close(fig)
    saved_files.append(prio_path)

    # 4. Line chart: Task completion over time (when completion dates exist)
    done_df = df[(df["status"] == "Completed") & (df["completion_date"] != "")].copy()
    if not done_df.empty:
        done_df["completion_date"] = pd.to_datetime(done_df["completion_date"], errors="coerce")
        done_df = done_df.dropna(subset=["completion_date"])
        if not done_df.empty:
            daily_counts = done_df.groupby("completion_date").size().sort_index()
            date_labels = [d.strftime("%Y-%m-%d") for d in daily_counts.index]
            counts = daily_counts.values

            fig, ax = plt.subplots(figsize=(7.0, 4.4))
            ax.plot(date_labels, counts, marker="o", linewidth=2.2, color="#264653")
            for idx, val in enumerate(counts):
                ax.annotate(str(int(val)), (idx, val), textcoords="offset points", xytext=(0, 8), ha="center")
            ax.set_title("Task Completion Over Time", fontweight="bold")
            ax.set_xlabel("Completion Date")
            ax.set_ylabel("Tasks Completed")
            ax.set_ylim(0, max(counts) + 1.2)
            plt.xticks(rotation=25, ha="right")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            line_path = os.path.join(output_dir, "completion_trend_line.png")
            fig.tight_layout()
            fig.savefig(line_path, dpi=150)
            plt.close(fig)
            saved_files.append(line_path)
    else:
        print("Note: Skipping completion trend line chart (no completed dates recorded yet).")

    print(f"\nGenerated {len(saved_files)} chart(s) in '{output_dir}/':")
    for path in saved_files:
        print(f"  - {path}")
    return saved_files
