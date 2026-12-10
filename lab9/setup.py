"""Builds the extensions of Lab 9 in place: python lab9/setup.py build_ext --inplace

C sources and annotation HTML go to artifacts/lab9/c, object files to artifacts/lab9/build,
so the source tree gets only the .so files (git-ignored).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from Cython.Build import cythonize
from setuptools import Extension, setup

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)  # the extensions are lab9.<name>, whichever directory this file is started from

NAMES = ("cython_addition", "cython_addition_typed", "integrate_cy", "heat_cy")
C_DIR = ROOT / "artifacts" / "lab9" / "c"

FLAGS = [] if sys.platform == "win32" else ["-O3"]

extensions = [
    Extension(f"lab9.{name}", [f"lab9/{name}.pyx"], extra_compile_args=FLAGS) for name in NAMES
]

setup(
    name="lab9",
    packages=["lab9"],
    ext_modules=cythonize(
        extensions,
        compiler_directives={"language_level": "3"},
        annotate=True,
        build_dir=str(C_DIR),
    ),
)
