"""Item 4: a component that returns the size of the given file."""

from __future__ import annotations

import os
from pathlib import Path

from lab8.components.base import Component, Plan
from lab8.melody import ensure_melody
from lab8.system import ComponentError


def human(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{size} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


class FileSize(Component):
    name = "file_size"
    handout_item = 4
    title = "File size"
    description = "Returns the size of a file in bytes (os.path.getsize); no argument = the generated melody."
    arg_label = "file path"

    def plan_any(self, arg: str | None = None, **_options) -> Plan:
        path = Path(arg).expanduser() if arg else ensure_melody()

        def action():
            if not path.is_file():
                raise ComponentError(f"not a file: {path}")
            size = os.path.getsize(path)
            return f"{path}: {size} bytes ({human(size)})", {"path": str(path), "bytes": size}

        return Plan(f"os.path.getsize({str(path)!r})", action)


COMPONENT = FileSize()
