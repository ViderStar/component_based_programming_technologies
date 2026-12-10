"""CLI demo of Lab 7: PyTorch → ONNX → C#, cross-entropy, C# → Python and Python → C#."""

from __future__ import annotations

import logging

from lab7 import cases, dotnet

logger = logging.getLogger(__name__)

CASES = (
    ("dotnet_sdk", cases.dotnet_sdk),
    ("train_export", cases.train_export),
    ("onnx_graph", cases.onnx_graph),
    ("csharp_sample", cases.csharp_sample),
    ("csharp_matches_python", cases.csharp_matches_python),
    ("cross_entropy", cases.cross_entropy),
    ("session_reuse", cases.session_reuse),
    ("csharp_embeds_python", cases.csharp_embeds_python),
    ("csharp_starts_python", cases.csharp_starts_python),
    ("python_uses_dotnet", cases.python_uses_dotnet),
    ("python_uses_own_dll", cases.python_uses_own_dll),
)


def run_lab7() -> dict[str, str]:
    if not dotnet.available():
        logger.info("Lab 7 skipped: the .NET SDK is missing (python scripts/fetch_runtimes.py)")
        return {"skipped": "no .NET SDK"}
    results: dict[str, str] = {}
    for name, case in CASES:
        results[name] = case()
        logger.info("%s -> %s", name, results[name])
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_lab7()
