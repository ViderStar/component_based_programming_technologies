"""Platform glue shared by the components: which OS, AppleScript, is an app running."""

from __future__ import annotations

import platform
import subprocess

SYSTEM = platform.system()  # "Darwin", "Windows" or "Linux"


class ComponentError(RuntimeError):
    """A component could not do its job: the application or the file is missing, the OS refused."""


def osascript(script: str, *args: str, timeout: float = 30.0) -> str:
    """Run AppleScript from stdin (`on run argv` receives *args, no shell quoting) and return stdout."""
    try:
        proc = subprocess.run(
            ["osascript", "-", *args], input=script, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise ComponentError(f"osascript timed out after {timeout:.0f} s") from exc
    if proc.returncode != 0:
        message = proc.stderr.strip()
        if "-1743" in message or "not authorized" in message.lower():
            message += "  (allow it in System Settings → Privacy & Security → Automation)"
        raise ComponentError(message)
    return proc.stdout.strip()


def mac_app_exists(name: str) -> bool:
    """`open -Ra` resolves the application without launching it."""
    return subprocess.run(["open", "-Ra", name], capture_output=True, check=False).returncode == 0


def mac_app_running(name: str) -> bool:
    """`application "X" is running` does not launch X, unlike `tell application "X"`."""
    return osascript(f'application "{name}" is running') == "true"


def require_mac_app(name: str) -> None:
    if not mac_app_exists(name):
        raise ComponentError(f"{name}.app is not installed")


def script_command(script: str, *args: str) -> str:
    """The shell form of an AppleScript call, for dry runs and logs."""
    return "osascript - " + " ".join(repr(a) for a in args) + " <<'AppleScript'\n" + script.strip() + "\nAppleScript"
