"""CLI demo of Lab 8: eight components found by importlib, dry runs, and (LAB8_LAUNCH=1) real launches."""

from __future__ import annotations

import logging

from lab8 import cases

logger = logging.getLogger(__name__)

CASES = (
    ("components_discovered", cases.components_discovered),
    ("melody_wav", cases.melody_wav),
    ("current_dir", cases.current_dir),
    ("file_size", cases.file_size),
    ("empty_file", cases.empty_file),
    ("dry_runs", cases.dry_runs),
    ("windows_branch", cases.windows_branch),
    ("linux_branch", cases.linux_branch),
    ("launch_excel", cases.launch_excel),
    ("launch_browser", cases.launch_browser),
    ("launch_media_player", cases.launch_media_player),
    ("launch_notepad_hello", cases.launch_notepad_hello),
    ("launch_notepad_title", cases.launch_notepad_title),
)


def run_lab8() -> dict[str, str]:
    results: dict[str, str] = {}
    for name, case in CASES:
        results[name] = case()
        logger.info("%s -> %s", name, results[name])
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_lab8()
