"""Item 8: a component that changes the title of an open Notepad window."""

from __future__ import annotations

import shutil
import subprocess

from lab8 import winapi
from lab8.components.base import Component, Plan
from lab8.system import ComponentError, mac_app_running, osascript, require_mac_app, script_command

DEFAULT_TITLE = "Lab 8: new title"

MAC_SCRIPT = """
on run argv
    set newTitle to item 1 of argv
    set wanted to item 2 of argv -- window id, "" = the front document window
    tell application "TextEdit"
        repeat with w in windows
            set isDocument to true
            try
                set documentName to name of document of w
            on error
                set isDocument to false -- the Open panel has no document
            end try
            if isDocument and (wanted is "" or ((id of w) as text) is wanted) then
                set name of w to newTitle
                return (id of w) as text
            end if
        end repeat
    end tell
    error "no open TextEdit document window"
end run
"""

WINDOWS_CODE = 'hwnd = FindWindowW("Notepad", None)\nSetWindowTextW(hwnd, title)'


class NotepadTitle(Component):
    name = "notepad_title"
    handout_item = 8
    title = "Notepad: change title"
    description = "Finds an open Notepad window (FindWindow / TextEdit window) and sets its title; option window_id picks one."
    arg_label = "new title"
    arg_default = DEFAULT_TITLE

    def plan_windows(self, arg: str | None = None, window_id: str | None = None, **_options) -> Plan:
        title = arg or DEFAULT_TITLE

        def action():
            hwnd = int(window_id, 0) if window_id else winapi.find_window("Notepad")
            if not hwnd:
                raise ComponentError("no open Notepad window (run notepad_hello first)")
            winapi.set_title(hwnd, title)
            return f"window {hwnd:#x} → {winapi.get_title(hwnd)!r}", {"hwnd": hwnd, "title": title}

        return Plan(WINDOWS_CODE, action)

    def plan_mac(self, arg: str | None = None, window_id: str | None = None, **_options) -> Plan:
        title = arg or DEFAULT_TITLE
        wanted = str(window_id or "")

        def action():
            require_mac_app("TextEdit")
            if not mac_app_running("TextEdit"):  # `tell` would launch it: FindWindow does not either
                raise ComponentError("no open TextEdit window (run notepad_hello first)")
            window = osascript(MAC_SCRIPT, title, wanted)
            return f"TextEdit window {window} → {title!r}", {"window_id": window, "title": title}

        return Plan(script_command(MAC_SCRIPT, title, wanted), action)

    def plan_linux(self, arg: str | None = None, window_id: str | None = None, **_options) -> Plan:
        title = arg or DEFAULT_TITLE
        selector = ["search", "--class", "gedit"] if not window_id else ["search", "--onlyvisible", "--name", window_id]

        def action():
            if not shutil.which("xdotool"):
                raise ComponentError("xdotool is required to retitle a window on X11")
            found = subprocess.run(["xdotool", *selector], capture_output=True, text=True, check=False).stdout.split()
            if not found:
                raise ComponentError("no matching editor window")
            subprocess.run(["xdotool", "set_window", "--name", title, found[0]], check=True)
            return f"window {found[0]} → {title!r}", {"window_id": found[0], "title": title}

        return Plan(f"xdotool {' '.join(selector)} | xdotool set_window --name {title!r}", action)


COMPONENT = NotepadTitle()
