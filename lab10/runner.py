"""CLI demo of Lab 10: interfaces, adapters and the component registry with zope.interface."""

from __future__ import annotations

import logging

from lab10 import cases

logger = logging.getLogger(__name__)

CASES = (
    ("contract_and_component", cases.contract_and_component),
    ("declared_is_not_checked", cases.declared_is_not_checked),
    ("declarations", cases.declarations),
    ("lab_output", cases.lab_output),
    ("send_needs_the_contract", cases.send_needs_the_contract),
    ("email_notifier", cases.email_notifier),
    ("second_legacy_api", cases.second_legacy_api),
    ("missing_adapter", cases.missing_adapter),
    ("registry_is_data", cases.registry_is_data),
    ("automatic_adaptation", cases.automatic_adaptation),
    ("registry_greeter", cases.registry_greeter),
    ("adapter_kinds", cases.adapter_kinds),
    ("extended_example", cases.extended_example),
    ("scalability", cases.scalability),
)


def run_lab10() -> dict[str, str]:
    results: dict[str, str] = {}
    for name, case in CASES:
        results[name] = case()
        logger.info("%s -> %s", name, results[name])
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_lab10()
