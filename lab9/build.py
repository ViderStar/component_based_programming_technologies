"""Builds the Cython extensions of Lab 9 when they are missing or older than their .pyx."""

from __future__ import annotations

import importlib
import importlib.machinery
import subprocess
import sys
import threading
from pathlib import Path
from types import ModuleType

from configs.cfg import ARTIFACTS_DIR, PROJECT_ROOT

LAB_DIR = PROJECT_ROOT / "lab9"
BUILD_DIR = ARTIFACTS_DIR / "lab9" / "build"
C_DIR = ARTIFACTS_DIR / "lab9" / "c"  # generated .c and the `cython -a` annotation .html (lab9/setup.py)
NAMES = ("cython_addition", "cython_addition_typed", "integrate_cy", "heat_cy")

_lock = threading.Lock()


def binary(name: str) -> Path | None:
    """The compiled module lab9/<name>.*.so (.pyd), if it exists."""
    for suffix in importlib.machinery.EXTENSION_SUFFIXES:
        path = LAB_DIR / f"{name}{suffix}"
        if path.exists():
            return path
    return None


def stale() -> list[str]:
    """Modules whose binary is missing or older than the .pyx, or whose annotation HTML is gone."""
    out = []
    for name in NAMES:
        built = binary(name)
        if built is None or built.stat().st_mtime < (LAB_DIR / f"{name}.pyx").stat().st_mtime or not annotation(name).exists():
            out.append(name)
    return out


def build() -> str:
    """`python lab9/setup.py build_ext --inplace`; returns the tail of the build log."""
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(LAB_DIR / "setup.py"), "build_ext", "--inplace", "--build-temp", str(BUILD_DIR)]
    done = subprocess.run(command, capture_output=True, text=True, cwd=PROJECT_ROOT)
    if done.returncode != 0:
        raise RuntimeError(f"Cython build failed (needs a C compiler):\n{done.stdout[-1500:]}\n{done.stderr[-1500:]}")
    return done.stdout[-400:]


def ensure_built() -> None:
    with _lock:
        if stale():
            build()


def load(name: str) -> ModuleType:
    """Import lab9.<name>, building it first if needed."""
    ensure_built()
    importlib.invalidate_caches()
    return importlib.import_module(f"lab9.{name}")


def annotation(name: str) -> Path:
    """The `cython -a` HTML of lab9/<name>.pyx."""
    return C_DIR / "lab9" / f"{name}.html"


if __name__ == "__main__":
    print(f"stale: {stale() or 'none'}")
    ensure_built()
    for module_name in NAMES:
        print(f"{module_name}: {binary(module_name)}")
