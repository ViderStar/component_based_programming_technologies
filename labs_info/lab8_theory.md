# Lab 8: Components that run other applications

## Terms

| Term | Meaning |
| --- | --- |
| component | a unit with a fixed interface that is found and loaded by name: here one Python module in `lab8/components/` exposing `COMPONENT`, a subclass of `Component` |
| `importlib.import_module` | loads a module by the string `"lab8.components.excel"`; `pkgutil.iter_modules` lists the modules of a package, so a new component is a new file and no registry edit |
| COM automation | `win32com.client.Dispatch("Excel.Application")` starts or attaches to Excel and returns an object whose properties (`Visible`) and methods (`Workbooks.Add`) are called late-bound |
| Win32 window API | `FindWindowW(class, title)` → `HWND`; `FindWindowExW(parent, None, "Edit", None)` → the child text control; `SendMessageW(edit, WM_SETTEXT, 0, text)` replaces its content; `SetWindowTextW(hwnd, title)` sets the title |
| `ctypes` | calls the DLLs of Windows without pywin32; argument types (`wintypes.HWND`, `LPCWSTR`) must be declared, otherwise 64-bit handles are truncated |
| Apple Events / AppleScript | the macOS way to control an application: `osascript` sends events such as `make new document` to TextEdit; the first call per target application needs the user's *Automation* permission |
| Accessibility (System Events) | reads the UI of any process (window titles, roles); its attributes such as `AXTitle` are read-only |
| `webbrowser.open` | opens a URL in the default browser on every OS |
| `wave` | reads and writes WAV: here a 16-bit mono PCM melody is synthesized |
| dry run | the component returns the exact command it would run and starts nothing |

## The eight components

| # | Module | Windows (the handout) | macOS (this machine) | Linux |
| --- | --- | --- | --- | --- |
| 1 | `excel` | `Dispatch("Excel.Application")`, `Visible = True`, `Workbooks.Add()` | AppleScript: `make new workbook` in Microsoft Excel | `libreoffice --calc` |
| 2 | `browser` | `webbrowser.open(url)` | the same; `app="Safari"` → `open -a Safari url` | the same |
| 3 | `media_player` | `wmplayer.exe /play file`, else `os.startfile` | QuickTime Player: `open` + `play` | vlc, mpv, totem, ffplay |
| 4 | `file_size` | `os.path.getsize` | the same | the same |
| 5 | `notepad_hello` | `notepad.exe`, `FindWindowW("Notepad")`, `FindWindowExW(…, "Edit")`, `WM_SETTEXT` | TextEdit: `make new document with properties {text:"Hello World"}` | gedit, mousepad, xed, kate |
| 6 | `empty_file` | `Path.touch` | the same | the same |
| 7 | `current_dir` | `os.getcwd` | the same | the same |
| 8 | `notepad_title` | `FindWindowW("Notepad")`, `SetWindowTextW` | AppleScript `set name of window` | `xdotool set_window --name` |

## The common interface

```
Component (lab8/components/base.py)
  name, handout_item, title, description, arg_label, arg_default
  run(arg=None, *, dry_run=False, system=None, **options) -> Result(ok, message, command, dry_run, data)
      └─ plan(arg, system) → plan_windows | plan_mac | plan_linux | plan_any → Plan(command, action)

lab8.registry.discover()
  pkgutil.iter_modules(lab8.components.__path__) → importlib.import_module → module.COMPONENT
```

`Plan.command` is the exact text of what runs (the AppleScript with its arguments, the Python calls of the COM branch), so `dry_run=True` shows it without starting anything, and the Windows branch can be printed on a Mac with `system="Windows"`.

## Changing the title of a Notepad window on macOS

What was tried on TextEdit (macOS 27.2.1), each read back with TextEdit and with System Events:

| Way | Result |
| --- | --- |
| `set name of window w to "T"` (TextEdit) | works: the visible title is `T`, System Events shows `T`; the document is still `Untitled`, so this is the exact analog of `SetWindowTextW` |
| `set name of document d to "T"` | works: renames the document and its window together (the analog of saving under a new name) |
| `save d in file` | the title becomes the file name (not used: it writes a file) |
| System Events: `set value of attribute "AXTitle" of window` | **silently ignored**: no error, the title is unchanged; accessibility attributes of a window title are read-only |

Details that matter:

- A cold start of TextEdit also creates a blank `Untitled` document, so the window of ours is found by `document of w is newDocument`, not as "window 1"; the Open panel has no document, a `try` skips it.
- The first Apple Event to an application triggers the Automation prompt; until the user answers it, `osascript` hangs (the call times out after 30 s). It was granted for Excel, QuickTime Player, TextEdit and System Events, and not answered for Safari, so the Safari check only looks at the process.
- `tell application "X" to quit` is asynchronous and is blocked by a save sheet of a modified document, so a test that started X first closes its documents with `saving no`.
- `tell application "TextEdit"` launches it; the title component asks `application "TextEdit" is running` first, as `FindWindowW` returns 0 for a window that does not exist.

## The music file

`lab8/melody.py` synthesizes the first two phrases of "Ode to Joy" with `wave`: 15 notes, 22050 Hz, 16-bit mono, sine plus 2nd and 3rd harmonics, a 10 ms attack and an 80 ms release against clicks. The file is `artifacts/lab8/melody.wav`: 4.8 s, 211 696 bytes = 44-byte header + 105 826 frames × 2.

## Safety of the checks

`LAB8_LAUNCH=1` (or the buttons of the window) opens the real applications. Before the launch a case asks whether the application already runs. It closes only its own workbook, document or window, without saving; it quits the application only if it started it (and kills it if a sheet blocks the quit).
