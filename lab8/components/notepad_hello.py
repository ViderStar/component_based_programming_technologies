"""Item 5: a component that opens a Notepad window and writes "Hello World" into it."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from lab8 import winapi
from lab8.components.base import Component, Plan
from lab8.system import ComponentError, osascript, require_mac_app, script_command

TEXT = "Hello World"

MAC_SCRIPT = """
on run argv
    tell application "TextEdit"
        activate
        set newDocument to make new document with properties {text:(item 1 of argv)}
        delay 0.3
        repeat with w in windows
            try
                if (document of w) is newDocument then return (id of w) as text
            end try
        end repeat
    end tell
    error "TextEdit did not show the new document"
end run
"""

WINDOWS_CODE = (
    'subprocess.Popen(["notepad.exe"])\n'
    'hwnd = FindWindowW("Notepad", None)\n'
    'edit = FindWindowExW(hwnd, None, "Edit", None)\n'
    "SendMessageW(edit, WM_SETTEXT, 0, text)"
)
LINUX_EDITORS = ("gedit", "mousepad", "xed", "kate", "pluma")


class NotepadHello(Component):
    name = "notepad_hello"
    handout_item = 5
    title = "Notepad: Hello World"
    description = "Opens a Notepad window (notepad.exe / TextEdit / gedit) and puts the text Hello World into it."
    arg_label = "text"
    arg_default = TEXT

    def plan_windows(self, arg: str | None = None, **_options) -> Plan:
        text = arg or TEXT

        def action():
            subprocess.Popen(["notepad.exe"])
            hwnd = winapi.wait_for_window("Notepad")
            if not hwnd:
                raise ComponentError("the Notepad window did not appear")
            edit = winapi.find_edit(hwnd)
            if not edit:
                raise ComponentError("Notepad has no Edit control (unknown Notepad version)")
            winapi.set_edit_text(edit, text)
            return f"notepad.exe window {hwnd:#x}: {text!r}", {"hwnd": hwnd, "text": text}

        return Plan(WINDOWS_CODE, action)

    def plan_mac(self, arg: str | None = None, **_options) -> Plan:
        text = arg or TEXT

        def action():
            require_mac_app("TextEdit")
            window = osascript(MAC_SCRIPT, text)
            return f"TextEdit window {window}: {text!r}", {"window_id": window, "text": text}

        return Plan(script_command(MAC_SCRIPT, text), action)

    def plan_linux(self, arg: str | None = None, **_options) -> Plan:
        text = arg or TEXT
        editor = next((e for e in LINUX_EDITORS if shutil.which(e)), None)

        def action():
            if not editor:
                raise ComponentError(f"none of {', '.join(LINUX_EDITORS)} is on PATH")
            file = Path(tempfile.mkdtemp(prefix="lab8_")) / "hello.txt"
            file.write_text(text + "\n", encoding="utf-8")
            process = subprocess.Popen([editor, str(file)])
            return f"{editor} {file}", {"pid": process.pid, "file": str(file), "text": text}

        return Plan(f"{editor or 'gedit'} <temp>/hello.txt", action)


COMPONENT = NotepadHello()
