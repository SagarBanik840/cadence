"""Interactive helper to display 4 clean live terminal screens for real screenshots.

Usage:
    .venv/bin/python report/screenshot_helper.py            # Interactive mode (pauses for each screenshot)
    .venv/bin/python report/screenshot_helper.py --preview  # Non-interactive preview of all 4 screens
"""

from __future__ import annotations

import argparse
import os
import pty
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PYTHON_BIN = str(ROOT_DIR / ".venv" / "bin" / "python")
PYTEST_BIN = str(ROOT_DIR / ".venv" / "bin" / "pytest")
SAMPLE_FILE = ROOT_DIR / "data" / "sample_tasks.json"
SCREENSHOTS_DIR = ROOT_DIR / "outputs" / "screenshots"


def run_in_pty(cmd: list[str], inputs: list[str], cwd: Path) -> str:
    """Run a real CLI command in a Linux pseudo-terminal so prompts and inputs echo naturally."""
    master_fd, slave_fd = pty.openpty()
    proc = subprocess.Popen(
        cmd,
        stdin=slave_fd,
        stdout=slave_fd,
        stderr=slave_fd,
        cwd=str(cwd),
        close_fds=True,
    )
    os.close(slave_fd)

    chunks: list[bytes] = []
    input_idx = 0
    seen_prompt_len = 0

    try:
        while True:
            ready, _, _ = select.select([master_fd], [], [], 0.05)
            if ready:
                try:
                    data = os.read(master_fd, 4096)
                except OSError:
                    break
                if not data:
                    break
                chunks.append(data)
            else:
                if proc.poll() is not None:
                    break

            combined = b"".join(chunks).decode("utf-8", errors="replace")
            if (
                input_idx < len(inputs)
                and len(combined) > seen_prompt_len
                and combined.rstrip(" ").endswith(":")
            ):
                os.write(master_fd, (inputs[input_idx] + "\n").encode("utf-8"))
                input_idx += 1
                seen_prompt_len = len(combined)
    finally:
        os.close(master_fd)
        proc.wait(timeout=10)

    return b"".join(chunks).decode("utf-8", errors="replace").replace("\r\n", "\n")


def _strip_all_after_menu(output: str) -> str:
    """Remove any trailing repeated main menu so each screenshot stays compact."""
    marker = "\n========================================================\n  CADENCE - Personal Productivity Management System"
    idx = output.find(marker)
    if idx != -1:
        return output[:idx].rstrip() + "\n"
    return output.rstrip() + "\n"


def build_screens() -> list[tuple[str, str, str]]:
    """Run all 4 real live demonstrations and return (filename, title, terminal_output)."""
    screens: list[tuple[str, str, str]] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        charts_dir = tmp_dir / "charts"

        # Screen 1: Main Menu + View Overdue Tasks
        data_1 = tmp_dir / "tasks_1.json"
        shutil.copy2(SAMPLE_FILE, data_1)
        out_1 = run_in_pty(
            [PYTHON_BIN, "main.py", "--data-file", str(data_1), "--charts-dir", str(charts_dir)],
            inputs=["2", "4", "0"],
            cwd=ROOT_DIR,
        )
        banner = "========================================================\n  CADENCE - Personal Productivity Management System"
        first_menu = out_1.find(banner)
        second_menu = out_1.find(banner, first_menu + len(banner))
        trimmed_1 = out_1[:second_menu].rstrip() + "\n" if second_menu != -1 else out_1
        screens.append(
            (
                "01_cli_menu_and_overdue.png",
                "Main Menu & Overdue Filter (Option 2 -> Filter 4)",
                "$ .venv/bin/python main.py\n" + trimmed_1,
            )
        )

        # Screen 2: Keyword Search ('Pandas') + Validation Error + Valid Add Task
        data_2 = tmp_dir / "tasks_2.json"
        shutil.copy2(SAMPLE_FILE, data_2)
        out_search = run_in_pty(
            [PYTHON_BIN, "main.py", "--data-file", str(data_2), "--charts-dir", str(charts_dir)],
            inputs=["6", "Pandas", "", "", "", "0"],
            cwd=ROOT_DIR,
        )
        search_start = out_search.find("--- Search Tasks ---")
        search_body = _strip_all_after_menu(out_search[search_start:]) if search_start != -1 else out_search

        out_crud = run_in_pty(
            [PYTHON_BIN, "main.py", "--data-file", str(data_2), "--charts-dir", str(charts_dir)],
            inputs=[
                "1", "X", "", "Project", "Medium", "2026-12-03", "45",
                "1", "Prepare Viva Demo Script", "Walk through Cadence features", "Project", "Medium", "2026-12-03", "45",
                "0",
            ],
            cwd=ROOT_DIR,
        )
        crud_start = out_crud.find("--- Add New Task ---")
        crud_body = out_crud[crud_start:] if crud_start != -1 else out_crud
        # Strip intermediate repeated menu banner between the two Add Task calls
        menu_banner = (
            "\n========================================================\n"
            "  CADENCE - Personal Productivity Management System\n"
            "========================================================\n"
            "  1. Add Task\n"
            "  2. View Tasks\n"
            "  3. Update Task\n"
            "  4. Mark Task Completed\n"
            "  5. Delete Task\n"
            "  6. Search Tasks\n"
            "  7. Productivity Analytics & Charts\n"
            "  8. Data Tools (Export CSV / Reset Sample / Clear)\n"
            "  0. Exit\n"
            "--------------------------------------------------------\n"
        )
        crud_body = crud_body.replace(menu_banner, "\n")
        if "Goodbye!" in crud_body:
            crud_body = crud_body.split("Select an option (0-8): 0")[0].rstrip() + "\n"

        screens.append(
            (
                "02_cli_search_and_crud.png",
                "Keyword Search ('Pandas'), Validation Rejection & Valid Add Task",
                search_body.rstrip() + "\n\n" + crud_body.rstrip() + "\n",
            )
        )

        # Screen 3: Corrupt JSON Recovery (.bak)
        corrupt_file = tmp_dir / "corrupt.json"
        corrupt_file.write_text("{broken json", encoding="utf-8")
        out_3 = run_in_pty(
            [PYTHON_BIN, "main.py", "--data-file", str(corrupt_file), "--charts-dir", str(charts_dir)],
            inputs=["y", "0"],
            cwd=ROOT_DIR,
        )
        screens.append(
            (
                "03_corrupt_json_recovery.png",
                "Corrupt JSON StorageError & Non-Destructive .bak Recovery",
                f"$ .venv/bin/python main.py --data-file corrupt.json\n{out_3}",
            )
        )

        # Screen 4: Real Pytest Run (Verbose modules + Full 58 passed summary)
        res_sub = subprocess.run(
            [
                PYTEST_BIN,
                "-v",
                "--color=yes",
                "tests/test_storage.py",
                "tests/test_manager.py",
                "tests/test_analytics_and_visualizer.py",
            ],
            cwd=str(ROOT_DIR),
            text=True,
            capture_output=True,
            check=True,
        )
        res_all = subprocess.run(
            [PYTEST_BIN, "-q", "--color=yes"],
            cwd=str(ROOT_DIR),
            text=True,
            capture_output=True,
            check=True,
        )
        screens.append(
            (
                "04_pytest_58_passed.png",
                "Automated Pytest Verification (58 Passed)",
                "$ .venv/bin/pytest -v tests/test_storage.py tests/test_manager.py tests/test_analytics_and_visualizer.py\n"
                + res_sub.stdout.rstrip()
                + "\n\n$ .venv/bin/pytest -q\n"
                + res_all.stdout.rstrip()
                + "\n",
            )
        )

    return screens


def main() -> None:
    parser = argparse.ArgumentParser(description="Display 4 live Cadence screens for screenshots.")
    parser.add_argument("--preview", action="store_true", help="Print all 4 screens without pausing.")
    args = parser.parse_args()

    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    screens = build_screens()

    for idx, (filename, title, content) in enumerate(screens, start=1):
        target = SCREENSHOTS_DIR / filename
        if not args.preview:
            os.system("clear")
        else:
            print(f"\n================ PREVIEW {idx}/4: {filename} ({len(content.splitlines())} lines) ================")

        print(content, end="")

        if not args.preview:
            print("\n" + "-" * 72)
            print(f"SCREENSHOT {idx}/4 ({title})")
            print(f"Save cropped terminal screenshot to:\n  {target}")
            input("Press Enter after saving this screenshot to continue...")

    if not args.preview:
        print(f"\nAll 4 screens shown! Saved screenshots folder: {SCREENSHOTS_DIR}")


if __name__ == "__main__":
    main()
