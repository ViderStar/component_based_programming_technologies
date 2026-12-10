"""The contract every component of Lab 8 follows: name, description, `run(arg, dry_run=...)` → Result."""

from __future__ import annotations

from abc import ABC
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from lab8.system import SYSTEM, ComponentError

Outcome = tuple[str, dict[str, Any]]  # message, data for the caller (window id, size, path…)


@dataclass(frozen=True)
class Plan:
    """What a component will do on one OS: the exact command (or API calls) and the action itself."""

    command: str
    action: Callable[[], Outcome]


@dataclass(frozen=True)
class Result:
    ok: bool
    message: str
    command: str
    dry_run: bool = False
    data: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return self.message


class Component(ABC):
    """A component = one module + this interface. Subclasses fill the metadata and `plan_<os>`.

    `plan_mac`, `plan_windows`, `plan_linux` build a Plan for the OS; a component that is plain Python
    implements `plan_any` instead. `run` is the only method callers use.
    """

    name: str = ""  # registry key, equals the module name
    handout_item: int = 0  # item number in the handout
    title: str = ""
    description: str = ""
    arg_label: str = ""  # what the optional argument means ("" = none)
    arg_default: str = ""  # shown in the GUI; the component also works with arg=None

    def run(self, arg: str | None = None, *, dry_run: bool = False, system: str | None = None, **options: Any) -> Result:
        plan = self.plan(arg, system or SYSTEM, **options)
        if dry_run:
            return Result(True, f"dry run: {plan.command}", plan.command, dry_run=True)
        message, data = plan.action()
        return Result(True, message, plan.command, data=data)

    def plan(self, arg: str | None, system: str, **options: Any) -> Plan:
        method = {"Darwin": "plan_mac", "Windows": "plan_windows", "Linux": "plan_linux"}.get(system)
        for candidate in (method, "plan_any"):
            if candidate and hasattr(self, candidate):
                return getattr(self, candidate)(arg, **options)
        raise ComponentError(f"{self.name}: no implementation for {system}")
