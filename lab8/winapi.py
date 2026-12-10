"""Win32 calls through ctypes for the Windows branch of Notepad components (no pywin32 needed).

Nothing here touches `ctypes.windll` at import time, so the module imports on any OS.
"""

from __future__ import annotations

import ctypes
import time
from ctypes import wintypes

WM_SETTEXT = 0x000C
EDIT_CLASSES = ("Edit", "RichEditD2DPT", "RICHEDIT50W")  # Notepad up to Windows 10, Windows 11 Notepad


def _user32():
    user32 = ctypes.WinDLL("user32", use_last_error=True)  # raises AttributeError off Windows: callers check the OS
    user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.FindWindowW.restype = wintypes.HWND
    user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.FindWindowExW.restype = wintypes.HWND
    user32.SetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
    user32.SetWindowTextW.restype = wintypes.BOOL
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    return user32


def find_window(class_name: str = "Notepad", title: str | None = None) -> int:
    """FindWindowW: handle of the first top-level window of the class (0 = none)."""
    return _user32().FindWindowW(class_name, title) or 0


def wait_for_window(class_name: str = "Notepad", timeout: float = 8.0) -> int:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        hwnd = find_window(class_name)
        if hwnd:
            return hwnd
        time.sleep(0.1)
    return 0


def find_edit(hwnd: int) -> int:
    """The text control of Notepad: a direct "Edit" child, else any descendant of an edit class."""
    user32 = _user32()
    edit = user32.FindWindowExW(hwnd, None, "Edit", None)
    if edit:
        return edit
    found: list[int] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visit(child, _param):
        buffer = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(child, buffer, 64)
        if buffer.value in EDIT_CLASSES:
            found.append(child)
            return False
        return True

    user32.EnumChildWindows(hwnd, visit, 0)
    return found[0] if found else 0


def set_edit_text(edit: int, text: str) -> None:
    """SendMessageW(edit, WM_SETTEXT, 0, text): replaces the whole content."""
    sender = ctypes.WinDLL("user32", use_last_error=True).SendMessageW  # own prototype: lParam is a string here
    sender.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPCWSTR]
    sender.restype = wintypes.LPARAM
    sender(edit, WM_SETTEXT, 0, text)


def set_title(hwnd: int, title: str) -> None:
    if not _user32().SetWindowTextW(hwnd, title):
        raise OSError(ctypes.get_last_error(), "SetWindowTextW failed")


def get_title(hwnd: int) -> str:
    buffer = ctypes.create_unicode_buffer(512)
    _user32().GetWindowTextW(hwnd, buffer, 512)
    return buffer.value
