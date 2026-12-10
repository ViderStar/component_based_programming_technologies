"""Dynamic component loading: every module of `lab8.components` is imported with importlib and must expose COMPONENT."""

from __future__ import annotations

import importlib
import pkgutil

from lab8 import components
from lab8.components.base import Component
from lab8.system import ComponentError

_loaded: dict[str, Component] = {}


def discover() -> dict[str, Component]:
    """Import every module of the package, check the contract, return the components by handout item."""
    if not _loaded:
        found: list[Component] = []
        for module_info in pkgutil.iter_modules(components.__path__):
            if module_info.name.startswith("_") or module_info.name == "base":
                continue
            module = importlib.import_module(f"{components.__name__}.{module_info.name}")
            component = getattr(module, "COMPONENT", None)
            if not isinstance(component, Component):
                raise ComponentError(f"{module.__name__} does not expose COMPONENT")
            if component.name != module_info.name:
                raise ComponentError(f"{module.__name__}: name {component.name!r} differs from the module name")
            found.append(component)
        _loaded.update({c.name: c for c in sorted(found, key=lambda c: c.handout_item)})
    return dict(_loaded)


def get(name: str) -> Component:
    try:
        return discover()[name]
    except KeyError:
        raise ComponentError(f"unknown component {name!r}; available: {', '.join(discover())}") from None
