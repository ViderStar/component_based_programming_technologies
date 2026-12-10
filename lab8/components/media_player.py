"""Item 3: a component that starts a media player and plays a music file."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from lab8.components.base import Component, Plan
from lab8.melody import ensure_melody
from lab8.system import ComponentError, osascript, require_mac_app, script_command

MAC_SCRIPT = """
on run argv
    set mediaFile to POSIX file (item 1 of argv)
    tell application "QuickTime Player"
        activate
        set d to open mediaFile
        play d
        return name of d
    end tell
end run
"""
LINUX_PLAYERS = ("vlc", "mpv", "totem", "ffplay")


class MediaPlayer(Component):
    name = "media_player"
    handout_item = 3
    title = "Media player"
    description = "Opens a music file in the system media player and plays it (wmplayer / QuickTime Player / vlc); no argument = the generated melody."
    arg_label = "music file"

    def _file(self, arg: str | None) -> Path:
        return Path(arg).expanduser().resolve() if arg else ensure_melody()

    def _check(self, path: Path) -> None:
        if not path.is_file():
            raise ComponentError(f"not a file: {path}")

    def plan_windows(self, arg: str | None = None, **_options) -> Plan:
        path = self._file(arg)
        player = shutil.which("wmplayer.exe") or r"C:\Program Files\Windows Media Player\wmplayer.exe"

        def action():
            self._check(path)
            if os.path.exists(player):
                process = subprocess.Popen([player, "/play", str(path)])
                return f"wmplayer.exe /play, pid {process.pid}", {"file": str(path), "pid": process.pid}
            os.startfile(str(path))  # type: ignore[attr-defined]  # the player associated with the file type
            return "os.startfile: default player", {"file": str(path)}

        return Plan(f'wmplayer.exe /play "{path}"  (else os.startfile)', action)

    def plan_mac(self, arg: str | None = None, **_options) -> Plan:
        path = self._file(arg)

        def action():
            self._check(path)
            require_mac_app("QuickTime Player")
            document = osascript(MAC_SCRIPT, str(path))
            return f"QuickTime Player is playing {document}", {"file": str(path), "document": document}

        return Plan(script_command(MAC_SCRIPT, str(path)), action)

    def plan_linux(self, arg: str | None = None, **_options) -> Plan:
        path = self._file(arg)
        player = next((p for p in LINUX_PLAYERS if shutil.which(p)), "xdg-open")

        def action():
            self._check(path)
            process = subprocess.Popen([player, str(path)])
            return f"{player}, pid {process.pid}", {"file": str(path), "pid": process.pid}

        return Plan(f"{player} {path}", action)


COMPONENT = MediaPlayer()
