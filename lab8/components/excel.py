"""Item 1: a component that starts MS Excel."""

from __future__ import annotations

import shutil
import subprocess

from lab8.components.base import Component, Plan
from lab8.system import ComponentError, mac_app_exists, osascript, require_mac_app, script_command

MAC_SCRIPT = """
on run argv
    tell application "Microsoft Excel"
        activate
        set wb to make new workbook
        return name of wb
    end tell
end run
"""

WINDOWS_CODE = (
    'excel = win32com.client.Dispatch("Excel.Application")\n'
    "excel.Visible = True\n"
    "workbook = excel.Workbooks.Add()"
)


class Excel(Component):
    name = "excel"
    handout_item = 1
    title = "MS Excel"
    description = "Starts Excel with a new empty workbook (COM on Windows, AppleScript on macOS, LibreOffice Calc elsewhere)."

    def plan_windows(self, arg: str | None = None, **_options) -> Plan:
        def action():
            try:
                import win32com.client  # pywin32, Windows only: imported lazily
            except ImportError as exc:
                raise ComponentError("pywin32 is required on Windows: uv pip install pywin32") from exc
            excel = win32com.client.Dispatch("Excel.Application")
            excel.Visible = True
            workbook = excel.Workbooks.Add()
            return f"Excel {excel.Version}, workbook {workbook.Name}", {"workbook": workbook.Name}

        return Plan(WINDOWS_CODE, action)

    def plan_mac(self, arg: str | None = None, **_options) -> Plan:
        def action():
            require_mac_app("Microsoft Excel")
            workbook = osascript(MAC_SCRIPT)
            return f"Microsoft Excel, new workbook {workbook}", {"workbook": workbook}

        return Plan(script_command(MAC_SCRIPT), action)

    def plan_linux(self, arg: str | None = None, **_options) -> Plan:
        binary = shutil.which("libreoffice") or shutil.which("soffice") or "libreoffice"

        def action():
            if not shutil.which(binary):
                raise ComponentError("neither libreoffice nor soffice is on PATH")
            process = subprocess.Popen([binary, "--calc"])
            return f"{binary} --calc, pid {process.pid}", {"pid": process.pid}

        return Plan(f"{binary} --calc", action)


COMPONENT = Excel()
