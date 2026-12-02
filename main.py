"""Main entry point for Cadence — Integrated Productivity Management System."""

from __future__ import annotations

import argparse
from pathlib import Path

from cadence.cli import CadenceCLI
from cadence.manager import TaskManager
from cadence.storage import JsonTaskStorage

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_FILE = BASE_DIR / "data" / "tasks.json"
DEFAULT_SAMPLE_FILE = BASE_DIR / "data" / "sample_tasks.json"
DEFAULT_CHARTS_DIR = BASE_DIR / "outputs" / "charts"
DEFAULT_EXPORT_FILE = BASE_DIR / "outputs" / "tasks_export.csv"


def parse_args() -> argparse.Namespace:
    """Parse optional file path overrides for testing or custom sessions."""
    parser = argparse.ArgumentParser(
        description="Cadence: Personal Productivity Management & Analytics System"
    )
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Path to the JSON task storage file (default: data/tasks.json).",
    )
    parser.add_argument(
        "--charts-dir",
        type=Path,
        default=DEFAULT_CHARTS_DIR,
        help="Directory where Matplotlib charts are saved (default: outputs/charts).",
    )
    return parser.parse_args()


def main() -> None:
    """Initialize storage, TaskManager, and launch the unified interactive CLI."""
    args = parse_args()
    storage = JsonTaskStorage(file_path=args.data_file, sample_path=DEFAULT_SAMPLE_FILE)
    manager = TaskManager(storage=storage)
    cli = CadenceCLI(
        manager=manager,
        charts_dir=args.charts_dir,
        export_path=DEFAULT_EXPORT_FILE,
    )
    cli.run()


if __name__ == "__main__":
    main()
