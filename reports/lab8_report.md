# Lab 8 report

**Institution**  
Belarusian State University of Informatics and Radioelectronics

Faculty of Computer Systems and Networks (FCSN), POIT, group PI

**Lab 8 report**  
Course: Component-Based Programming Technologies

**Topic:** Python components that run other applications: Excel, a browser, a media player, Notepad, files

| | |
| --- | --- |
| Author | Artsem Lebiadzevich, year-2 MSc, FCSN, POIT, PI |
| Supervisor | Oleg German, PhD, Associate Professor |
| Minsk | 2026 |

---

## 1. Goal

Build eight components, each in its own Python module: start MS Excel, start a web browser, start a media player with a music file, return the size of a file, open Notepad with the text Hello World, create an empty text file, show the current directory, change the title of an open Notepad window. Give them one interface and load them dynamically. Check them on the available OS (macOS), keep the Windows branch of the handout correct.

## 2. Work done

1. [`lab8/components/base.py`](../lab8/components/base.py): the contract `Component` (name, description, `run(arg, dry_run=…)` → `Result`). A component implements `plan_windows`, `plan_mac`, `plan_linux` or `plan_any`; a `Plan` holds the exact command and the action, so `dry_run=True` prints the command and starts nothing.
2. [`lab8/components/`](../lab8/components/): one module per item of the handout: `excel`, `browser`, `media_player`, `file_size`, `notepad_hello`, `empty_file`, `current_dir`, `notepad_title`.
3. [`lab8/registry.py`](../lab8/registry.py): `pkgutil.iter_modules` + `importlib.import_module` find every module of the package and take its `COMPONENT`; a new component is one new file.
4. [`lab8/winapi.py`](../lab8/winapi.py): `FindWindowW`, `FindWindowExW`, `EnumChildWindows`, `SendMessageW(WM_SETTEXT)`, `SetWindowTextW` through `ctypes` (no pywin32). Excel on Windows uses `win32com` imported lazily.
5. [`lab8/melody.py`](../lab8/melody.py): the music file, 15 notes of "Ode to Joy" written with `wave` into `artifacts/lab8/melody.wav`.
6. [`lab8/cases.py`](../lab8/cases.py), [`runner.py`](../lab8/runner.py), [`gui.py`](../lab8/gui.py): 13 cases (8 without launches, 5 with real applications), CLI `python main.py --lab 8`, window `--lab 8 --gui` with the component list, an argument field, Run / Dry run and the Cases panel.
7. [`tests/test_lab8.py`](../tests/test_lab8.py): 13 tests; real applications only with `LAB8_LAUNCH=1`.

Theory: [`labs_info/lab8_theory.md`](../labs_info/lab8_theory.md). Handout: `TASKS/ЗАДАНИЯ.docx`.

![Lab 8 window](screenshots/lab8.png)

## 3. Differences from the handout

- The handout is for Windows (Excel by COM, `notepad.exe` by `FindWindow`). Windows branch is written and printable (`system="Windows"`), but was not run: the machine is a Mac. On macOS the analogs are Microsoft Excel by AppleScript, QuickTime Player, TextEdit.
- Title of a window on macOS: `set name of window` of TextEdit works and is read back by System Events; setting the accessibility attribute `AXTitle` is silently ignored (read-only), `set name of document` renames the document together with its window.
- The Windows 11 Notepad has no `Edit` child, its control is `RichEditD2DPT`; `find_edit` takes `Edit` first and then walks the descendants with `EnumChildWindows`.
- `FindWindowW("Notepad")` returns 0 when there is no window; the macOS branch asks `application "TextEdit" is running` first, otherwise `tell` would launch TextEdit.
- `wmplayer.exe` may be missing on a new Windows; the branch falls back to `os.startfile`.
- A cold start of TextEdit also creates a blank document, so the window of ours is found by `document of w is newDocument`, not as the first window.
- The browser case is checked with Safari: reading a Safari tab needs a separate Automation permission, which was not granted, so the case only checks that Safari runs and stops it (it never touches the default browser of the user).
- Safety of the checks: a case notes whether the application was already running, closes only its own workbook/document without saving, quits only an application it started.

## 4. Results

`LAB8_LAUNCH=1 python -m lab8.runner` (the same cases as `python main.py --lab 8`) prints:

```
components_discovered -> 1:excel, 2:browser, 3:media_player, 4:file_size, 5:notepad_hello, 6:empty_file, 7:current_dir, 8:notepad_title
melody_wav -> 4.8 s, 22050 Hz, 105826 frames, 16-bit mono
current_dir -> /Users/artyo/Projects/component_based_programming_technologies; after os.chdir the component reports the new directory
file_size -> melody.wav: 211696 bytes = 44 + 105826 x 2
empty_file -> created, 0 bytes; repeated call keeps it; a file with content is refused
dry_runs -> excel -> osascript; browser -> webbrowser.open; media_player -> osascript; notepad_hello -> osascript; notepad_title -> osascript; nothing was started
windows_branch -> excel: Dispatch(Excel.Application); media: wmplayer.exe /play; notepad: FindWindowW + FindWindowExW(Edit) + WM_SETTEXT; title: SetWindowTextW
linux_branch -> libreoffice --calc, webbrowser, vlc/mpv/xdg-open, gedit, xdotool
launch_excel -> Microsoft Excel, new workbook Book1; verified in the application, closed without saving
launch_browser -> Safari opened https://example.com/; Safari is running, stopped again
launch_media_player -> QuickTime Player is playing melody.wav; verified playing = true, closed
launch_notepad_hello -> TextEdit window 31847: 'Hello World'; the document text read back is 'Hello World', closed without saving
launch_notepad_title -> TextEdit window 31858 -> 'Lab 8 renamed window'; window title 'Lab 8 renamed window' (also in System Events), document name stays 'Untitled 3'; closed
```

Without `LAB8_LAUNCH=1` the five launching cases print `skipped`. `python -m unittest tests.test_lab8`: 13 tests, OK (with the flag: the same 13, 9 s).

| Component | macOS result |
| --- | --- |
| excel | Excel 16.115.3 opens a new workbook `Book1`; read back from Excel |
| browser | Safari opens `https://example.com/` through `open -a`; the URL itself was not read back (no permission) |
| media_player | QuickTime Player opens `melody.wav`, `playing` is true |
| file_size | 211696 bytes = 44-byte header + 105826 frames × 2 |
| notepad_hello | TextEdit document with text `Hello World`, text read back |
| empty_file | 0-byte file; a file with content is refused |
| current_dir | follows `os.chdir` |
| notepad_title | window title changed, seen by TextEdit and System Events |

## 5. Conclusions

A component here is a module plus a contract: the registry finds `COMPONENT` in every module of the package by name, and the caller needs only `run(arg, dry_run)`. The same interface hides three OS branches; the dry run prints the exact command, which also makes the Windows branch testable on a Mac as text. What differs between systems is the way to the window: on Windows a window class and a handle, on macOS an application scripting dictionary. Changing a title shows the limits: AppleScript changes it, accessibility does not (and does not report the failure). Real launches need a safety rule: close only what was opened, quit only what was started.

## 6. Control questions

1. **What makes a Python module a component?**  
   A fixed interface (`Component.run`), metadata (name, description) and loading by name (`importlib`), without the caller importing the module by hand.

2. **How does Python start Excel on Windows?**  
   `win32com.client.Dispatch("Excel.Application")`; `Visible = True` shows the window, `Workbooks.Add()` creates a workbook.

3. **How do you put a string into a Notepad window?**  
   Start `notepad.exe`, find the window with `FindWindowW("Notepad", None)`, its text control with `FindWindowExW(hwnd, None, "Edit", None)`, send `SendMessageW(edit, WM_SETTEXT, 0, text)`.

4. **How is the title changed?**  
   `SetWindowTextW(hwnd, title)`; on macOS `set name of window` in AppleScript.

5. **What is a dry run for?**  
   The component returns the command without executing it, so tests do not open applications and the Windows branch is visible on any OS.
