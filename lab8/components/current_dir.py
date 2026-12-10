"""Item 7: a component that shows the path of the current directory."""

from __future__ import annotations

import os

from lab8.components.base import Component, Plan


class CurrentDir(Component):
    name = "current_dir"
    handout_item = 7
    title = "Current directory"
    description = "Returns the path of the current working directory (os.getcwd)."

    def plan_any(self, arg: str | None = None, **_options) -> Plan:
        def action():
            path = os.getcwd()
            return path, {"path": path}

        return Plan("os.getcwd()", action)


COMPONENT = CurrentDir()
