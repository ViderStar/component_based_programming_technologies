"""Item 6: a component that creates an empty text file."""

from __future__ import annotations

from pathlib import Path

from lab8.components.base import Component, Plan
from lab8.melody import OUT_DIR
from lab8.system import ComponentError

DEFAULT_PATH = OUT_DIR / "empty.txt"


class EmptyFile(Component):
    name = "empty_file"
    handout_item = 6
    title = "Empty text file"
    description = "Creates an empty text file; refuses to overwrite a file that has content."
    arg_label = "file path"
    arg_default = str(DEFAULT_PATH)

    def plan_any(self, arg: str | None = None, **_options) -> Plan:
        path = Path(arg).expanduser() if arg else DEFAULT_PATH

        def action():
            if path.exists() and (not path.is_file() or path.stat().st_size):
                raise ComponentError(f"{path} exists and is not an empty file")
            existed = path.exists()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            return f"{'already exists' if existed else 'created'}: {path} (0 bytes)", {"path": str(path), "created": not existed}

        return Plan(f"Path({str(path)!r}).touch()", action)


COMPONENT = EmptyFile()
