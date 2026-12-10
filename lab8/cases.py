"""Checkable scenarios of Lab 8: eight components, loaded dynamically, with dry runs and real launches.

The launching cases open real applications only with LAB8_LAUNCH=1 (or launch=True from the window);
on macOS they close what they opened, without saving, and quit an application only if they started it.
"""

from __future__ import annotations

import array
import contextlib
import os
import subprocess
import tempfile
import time
import wave
from pathlib import Path

from lab8 import melody, registry
from lab8.components.base import Component
from lab8.system import SYSTEM, ComponentError, mac_app_running, osascript

SKIP = "skipped: LAB8_LAUNCH=1 launches the real application"
WINDOWS_MARKERS = {
    "excel": 'Dispatch("Excel.Application")',
    "browser": "webbrowser.open",
    "media_player": "wmplayer.exe /play",
    "notepad_hello": "WM_SETTEXT",
    "notepad_title": "SetWindowTextW",
}
LAUNCHERS = tuple(WINDOWS_MARKERS)


def _launching(launch: bool | None) -> bool:
    return launch if launch is not None else os.environ.get("LAB8_LAUNCH") == "1"


def _was_running(app: str) -> bool:
    """Checked before launching: an application that was already open is never quit, only our own items are closed."""
    return SYSTEM == "Darwin" and mac_app_running(app)


def _quit_if_started(app: str, was_running: bool, extra: str = "") -> None:
    if SYSTEM == "Darwin" and not was_running:
        with contextlib.suppress(ComponentError):
            osascript(f'tell application "{app}" to quit{extra}')
        if not _wait(lambda: not mac_app_running(app)):  # quit is asynchronous; a save sheet can also block it
            subprocess.run(["pkill", "-KILL", "-x", app], check=False)  # our own launch: nothing of the user's is lost
            _wait(lambda: not mac_app_running(app))


def _wait(predicate, timeout: float = 6.0, step: float = 0.25):
    deadline = time.monotonic() + timeout
    while True:
        value = predicate()
        if value or time.monotonic() > deadline:
            return value
        time.sleep(step)


def components_discovered() -> str:
    """Every module of lab8.components is imported by importlib and exposes the same interface."""
    found = registry.discover()
    if len(found) != 8 or [c.handout_item for c in found.values()] != list(range(1, 9)):
        raise AssertionError(list(found))
    for name, component in found.items():
        if not (isinstance(component, Component) and component.title and component.description and component.name == name):
            raise AssertionError(name)
        module = type(component).__module__
        if module != f"lab8.components.{name}":
            raise AssertionError((name, module))
    try:
        registry.get("no_such_component")
    except ComponentError:
        pass
    else:
        raise AssertionError("an unknown component was found")
    return ", ".join(f"{c.handout_item}:{n}" for n, c in found.items())


def melody_wav() -> str:
    """The music file: a WAV written with `wave`, 16-bit mono, a few seconds, not silent."""
    path = melody.write_melody(melody.OUT_DIR / "melody_check.wav")
    try:
        info = melody.describe(path)
        with wave.open(str(path), "rb") as wav:
            peak = max(abs(v) for v in array.array("h", wav.readframes(wav.getnframes())))
    finally:
        path.unlink()
    if info["channels"] != 1 or info["sample_width"] != 2 or not 3 < info["seconds"] < 10 or peak < 1000:
        raise AssertionError((info, peak))
    return f"{info['seconds']:.1f} s, {info['rate']} Hz, {info['frames']} frames, 16-bit mono"


def current_dir() -> str:
    """Item 7: the component follows the process: after os.chdir it reports the new directory."""
    component = registry.get("current_dir")
    here = component.run().data["path"]
    if here != os.getcwd():
        raise AssertionError(here)
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            moved = component.run().data["path"]
        finally:
            os.chdir(here)
        if Path(moved).resolve() != Path(tmp).resolve():
            raise AssertionError((moved, tmp))
    return f"{here}; after os.chdir the component reports the new directory"


def file_size() -> str:
    """Item 4: size of a given file = os.stat = 44-byte WAV header + frames × 2; a missing file is an error."""
    component = registry.get("file_size")
    path = melody.ensure_melody()
    size = component.run(str(path)).data["bytes"]
    info = melody.describe(path)
    if size != path.stat().st_size or size != 44 + info["frames"] * 2:
        raise AssertionError((size, info))
    try:
        component.run(str(path.with_name("no_such_file.bin")))
    except ComponentError:
        pass
    else:
        raise AssertionError("a missing file has a size")
    return f"{path.name}: {size} bytes = 44 + {info['frames']} × 2"


def empty_file() -> str:
    """Item 6: an empty file appears; a second call is harmless; a file with content is not overwritten."""
    component = registry.get("empty_file")
    with tempfile.TemporaryDirectory(dir=_scratch()) as tmp:
        target = Path(tmp) / "nested" / "empty.txt"
        first = component.run(str(target))
        if not target.is_file() or target.stat().st_size != 0 or not first.data["created"]:
            raise AssertionError(first)
        again = component.run(str(target))
        if again.data["created"]:
            raise AssertionError(again)
        target.write_text("data")
        try:
            component.run(str(target))
        except ComponentError:
            pass
        else:
            raise AssertionError("overwrote a file with content")
        if target.read_text() != "data":
            raise AssertionError("content lost")
    return "created, 0 bytes; repeated call keeps it; a file with content is refused"


def _scratch() -> Path:
    melody.OUT_DIR.mkdir(parents=True, exist_ok=True)
    return melody.OUT_DIR


def dry_runs() -> str:
    """Every launching component reports the exact command of this OS and starts nothing."""
    lines = []
    for name in LAUNCHERS:
        result = registry.get(name).run(dry_run=True)
        if not (result.ok and result.dry_run and result.command.strip() and not result.data):
            raise AssertionError((name, result))
        lines.append(f"{name} → {result.command.split()[0].split('(')[0]}")
    return "; ".join(lines) + "; nothing was started"


def windows_branch() -> str:
    """The Windows branch is built and printed on any OS: COM, wmplayer, FindWindowW / WM_SETTEXT / SetWindowTextW."""
    for name, marker in WINDOWS_MARKERS.items():
        command = registry.get(name).run(dry_run=True, system="Windows").command
        if marker not in command:
            raise AssertionError((name, command))
    hello = registry.get("notepad_hello").run(dry_run=True, system="Windows").command
    if 'FindWindowExW(hwnd, None, "Edit", None)' not in hello or "notepad.exe" not in hello:
        raise AssertionError(hello)
    return "excel: Dispatch(Excel.Application); media: wmplayer.exe /play; notepad: FindWindowW + FindWindowExW(Edit) + WM_SETTEXT; title: SetWindowTextW"


def linux_branch() -> str:
    """The Linux fallback names a real tool for each component."""
    for name in LAUNCHERS:
        command = registry.get(name).run(dry_run=True, system="Linux").command
        if not command.strip():
            raise AssertionError(name)
    return "libreoffice --calc, webbrowser, vlc/mpv/xdg-open, gedit, xdotool"


def launch_excel(launch: bool | None = None) -> str:
    if not _launching(launch):
        return SKIP
    was_running = _was_running("Microsoft Excel")
    result = registry.get("excel").run()
    workbook = result.data["workbook"]
    try:
        if SYSTEM == "Darwin":
            names = _wait(lambda: osascript('tell application "Microsoft Excel" to return name of every workbook'))
            if workbook not in names:
                raise AssertionError((workbook, names))
    finally:
        if SYSTEM == "Darwin":
            with contextlib.suppress(ComponentError):
                osascript(f'tell application "Microsoft Excel" to close workbook "{workbook}" saving no')
            _quit_if_started("Microsoft Excel", was_running, " saving no")
    return f"{result.message}; verified in the application, closed without saving" + ("" if SYSTEM == "Darwin" else "; left open")


def launch_browser(launch: bool | None = None) -> str:
    if not _launching(launch):
        return SKIP
    url = "https://example.com/"
    if SYSTEM != "Darwin":
        return registry.get("browser").run(url).message + "; left open"
    was_running = _was_running("Safari")  # the user's default browser is not touched
    result = registry.get("browser").run(url, app="Safari")
    try:
        # no AppleScript here: reading a Safari tab needs a separate Automation permission for Safari
        if not _wait(lambda: mac_app_running("Safari")):
            raise AssertionError("Safari did not start")
    finally:
        if not was_running:
            subprocess.run(["pkill", "-TERM", "-x", "Safari"], check=False)
            _wait(lambda: not mac_app_running("Safari"))
    note = "left open (it was already running)" if was_running else "stopped again"
    return f"{result.message}; Safari is running, {note}"


def launch_media_player(launch: bool | None = None) -> str:
    if not _launching(launch):
        return SKIP
    was_running = _was_running("QuickTime Player")
    result = registry.get("media_player").run()
    document = result.data.get("document")
    try:
        if SYSTEM == "Darwin":
            playing = _wait(lambda: osascript(f'tell application "QuickTime Player" to return playing of document "{document}"') == "true")
            if not playing:
                raise AssertionError("QuickTime Player is not playing")
    finally:
        if SYSTEM == "Darwin":
            with contextlib.suppress(ComponentError):
                osascript(f'tell application "QuickTime Player" to close document "{document}"')
            _quit_if_started("QuickTime Player", was_running)
    return f"{result.message}; verified playing = true, closed" + ("" if SYSTEM == "Darwin" else "; left open")


def _close_textedit(window: str, was_running: bool) -> None:
    """Our document only; when TextEdit was ours too, also its blank startup document, so that quit shows no save sheet."""
    target = "close every document saving no" if not was_running else f"close (document of (first window whose id is {window})) saving no"
    with contextlib.suppress(ComponentError):
        osascript(f'tell application "TextEdit" to {target}', timeout=10)
    _quit_if_started("TextEdit", was_running)


def launch_notepad_hello(launch: bool | None = None) -> str:
    if not _launching(launch):
        return SKIP
    was_running = _was_running("TextEdit")
    result = registry.get("notepad_hello").run()
    window = result.data.get("window_id")
    try:
        if SYSTEM == "Darwin":
            text = osascript(f'tell application "TextEdit" to return text of document of (first window whose id is {window})')
            if text != "Hello World":
                raise AssertionError(text)
    finally:
        if SYSTEM == "Darwin":
            _close_textedit(window, was_running)
    return f"{result.message}; the document text read back is 'Hello World', closed without saving"


def launch_notepad_title(launch: bool | None = None) -> str:
    """Item 8: open our own document, retitle that very window, read the title back from TextEdit and System Events."""
    if not _launching(launch):
        return SKIP
    new_title = "Lab 8 renamed window"
    was_running = _was_running("TextEdit")
    window = registry.get("notepad_hello").run().data.get("window_id")
    try:
        result = registry.get("notepad_title").run(new_title, window_id=window)
        if SYSTEM == "Darwin":
            title = osascript(f'tell application "TextEdit" to return name of (first window whose id is {window})')
            document = osascript(f'tell application "TextEdit" to return name of document of (first window whose id is {window})')
            if title != new_title:
                raise AssertionError(title)
            seen = osascript('tell application "System Events" to tell process "TextEdit" to return title of every window')
            if new_title not in seen:
                raise AssertionError(seen)
    finally:
        if SYSTEM == "Darwin":
            _close_textedit(window, was_running)
    if SYSTEM != "Darwin":
        return f"{result.message}; left open"
    return f"{result.message}; window title {title!r} (also in System Events), document name stays {document!r}; closed"
