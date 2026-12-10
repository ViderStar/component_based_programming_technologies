"""CLI demo of Lab 9: Cython addition, numerical integration, the heat equation and pyximport."""

from __future__ import annotations

import logging

from lab9 import cases

logger = logging.getLogger(__name__)

CASES = (
    ("built", cases.built),
    ("addition_untyped", cases.addition_untyped),
    ("addition_typed", cases.addition_typed),
    ("addition_speed", cases.addition_speed),
    ("integrate_values", cases.integrate_values),
    ("integrate_speed", cases.integrate_speed),
    ("cdef_vs_cpdef", cases.cdef_vs_cpdef),
    ("heat_profile", cases.heat_profile),
    ("heat_speed", cases.heat_speed),
    ("heat_annotation", cases.heat_annotation),
    ("pyximport_import", cases.pyximport_import),
)


def run_lab9() -> dict[str, str]:
    results: dict[str, str] = {}
    for name, case in CASES:
        results[name] = case()
        logger.info("%s -> %s", name, results[name])
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_lab9()
