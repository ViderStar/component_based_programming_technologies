"""Finding the .NET SDK, building the C# projects of Lab 7 and running them with the right environment."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

from configs.cfg import ARTIFACTS_DIR, PROJECT_ROOT, TOOLS_DIR

CSHARP_DIR = PROJECT_ROOT / "lab7" / "csharp"
SCRIPT = PROJECT_ROOT / "lab7" / "python" / "script.py"
BUILD_DIR = ARTIFACTS_DIR / "lab7" / "dotnet"  # --artifacts-path: bin/ and obj/ stay out of the sources
PROJECTS = ("IrisOnnxInference", "MyCSharpLib", "PythonHost")


class DotnetUnavailable(RuntimeError):
    """The .NET SDK is missing; the message says how to get it."""


def find_root() -> Path | None:
    """DOTNET_ROOT, then tools/dotnet of scripts/fetch_runtimes.py, then `dotnet` on PATH."""
    candidates = [Path(os.environ["DOTNET_ROOT"])] if os.environ.get("DOTNET_ROOT") else []
    candidates.append(TOOLS_DIR / "dotnet")
    on_path = shutil.which("dotnet")
    if on_path:
        candidates.append(Path(on_path).resolve().parent)
    for root in candidates:
        if (root / "dotnet").is_file() and any((root / "sdk").glob("*")):
            return root
    return None


def require() -> Path:
    root = find_root()
    if root is None:
        raise DotnetUnavailable("the .NET SDK is missing: run `python scripts/fetch_runtimes.py` or set DOTNET_ROOT")
    return root


def available() -> bool:
    return find_root() is not None


def environment(extra: dict[str, str] | None = None) -> dict[str, str]:
    root = require()
    env = dict(os.environ)
    env.update(
        DOTNET_ROOT=str(root),
        DOTNET_CLI_TELEMETRY_OPTOUT="1",
        DOTNET_NOLOGO="1",
        DOTNET_SKIP_FIRST_TIME_EXPERIENCE="1",
        PATH=f"{root}{os.pathsep}{env.get('PATH', '')}",
    )
    env.update(extra or {})
    return env


def sdk_version() -> str:
    return subprocess.run([str(require() / "dotnet"), "--version"], capture_output=True, text=True, env=environment(), check=True).stdout.strip()


def output_dir(project: str) -> Path:
    return BUILD_DIR / "bin" / project / "release"


def _newest_source(project: str) -> float:
    files = [path for path in (CSHARP_DIR / project).rglob("*") if path.is_file()]
    if project == "IrisOnnxInference":  # the model is copied next to the program at build time
        files += [ARTIFACTS_DIR / "lab7" / name for name in ("iris_model.onnx", "iris_scaler.json") if (ARTIFACTS_DIR / "lab7" / name).exists()]
    return max(path.stat().st_mtime for path in files)


def build(project: str, force: bool = False) -> Path:
    """`dotnet build -c Release`; skipped when the DLL is newer than every source file."""
    dll = output_dir(project) / f"{project}.dll"
    if not force and dll.exists() and dll.stat().st_mtime >= _newest_source(project):
        return dll
    completed = subprocess.run(
        [str(require() / "dotnet"), "build", str(CSHARP_DIR / project / f"{project}.csproj"), "-c", "Release", "--artifacts-path", str(BUILD_DIR), "-nologo", "-v", "q"],
        capture_output=True,
        text=True,
        env=environment(),
        timeout=900,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"dotnet build {project} failed:\n{completed.stdout[-3000:]}{completed.stderr[-2000:]}")
    dll.touch()
    return dll


def libpython() -> Path:
    """The shared libpython of the running interpreter, for Python.NET embedded in C#."""
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    names = {"darwin": f"libpython{version}.dylib", "win32": f"python{version.replace('.', '')}.dll"}.get(sys.platform, f"libpython{version}.so")
    for folder in (Path(sys.base_prefix) / "lib", Path(sys.base_prefix), Path(sysconfig.get_config_var("LIBDIR") or "")):
        for candidate in (folder / names, *folder.glob(names + ".*")):
            if candidate.is_file():
                return candidate
    raise FileNotFoundError(f"{names} not found under {sys.base_prefix}: this Python is built without a shared library")


def python_environment() -> dict[str, str]:
    """What PythonHost needs to start this very Python: the library, its home, the venv packages and the project."""
    return {
        "PYTHONNET_PYDLL": str(libpython()),
        "PYTHONHOME": sys.base_prefix,
        "PYTHONPATH": os.pathsep.join([sysconfig.get_paths()["purelib"], str(PROJECT_ROOT)]),
        "LAB7_PYTHON": sys.executable,
        "LAB7_SCRIPT": str(SCRIPT),
    }


def run(project: str, *args: str, env: dict[str, str] | None = None, timeout: float = 120) -> subprocess.CompletedProcess:
    dll = build(project)
    completed = subprocess.run(
        [str(require() / "dotnet"), str(dll), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment(env),
        timeout=timeout,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"{project} exited with {completed.returncode}:\n{completed.stderr[-3000:] or completed.stdout[-3000:]}")
    return completed


def run_json(project: str, *args: str, env: dict[str, str] | None = None) -> dict:
    return json.loads(run(project, *args, "--json", env=env).stdout.strip().splitlines()[-1])
