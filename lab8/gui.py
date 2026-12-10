"""Lab 8 window: the eight components from the registry, an argument field, a log and the Cases panel."""

from __future__ import annotations

import threading
from functools import partial

import wx

from lab8 import cases, registry
from ui.cases import CasePanel
from ui.theme import MUTED, PAGE_BG, TEXT, append_log, apply_window_icon, make_header, make_log, styled_button


class ComponentPanel(wx.Panel):
    """List of components, the argument of the selected one, Run / Dry run, and what happened."""

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        self.components = list(registry.discover().values())
        sizer = wx.BoxSizer(wx.VERTICAL)
        caption = wx.StaticText(self, label="Components (loaded with importlib)")
        caption.SetFont(wx.Font(11, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        caption.SetForegroundColour(TEXT)  # the system dark theme would paint it white on the white card
        sizer.Add(caption, 0, wx.ALL, 10)

        self.list = wx.ListBox(self, choices=[f"{c.handout_item}.  {c.title}" for c in self.components], size=(-1, 210))
        self.list.SetSelection(0)
        self.list.Bind(wx.EVT_LISTBOX, lambda _e: self.select())
        sizer.Add(self.list, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)

        self.description = wx.StaticText(self, label="")
        self.description.SetForegroundColour(MUTED)
        sizer.Add(self.description, 0, wx.EXPAND | wx.ALL, 10)

        self.arg_label = wx.StaticText(self, label="")
        self.arg_label.SetForegroundColour(TEXT)
        sizer.Add(self.arg_label, 0, wx.LEFT | wx.RIGHT, 10)
        self.arg = wx.TextCtrl(self)
        sizer.Add(self.arg, 0, wx.EXPAND | wx.ALL, 10)

        row = wx.BoxSizer(wx.HORIZONTAL)
        self.run_button = styled_button(self, "Run")
        self.dry_button = styled_button(self, "Dry run", primary=False)
        self.run_button.Bind(wx.EVT_BUTTON, lambda _e: self.execute(dry_run=False))
        self.dry_button.Bind(wx.EVT_BUTTON, lambda _e: self.execute(dry_run=True))
        row.Add(self.run_button, 1, wx.RIGHT, 6)
        row.Add(self.dry_button, 1)
        sizer.Add(row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)

        self.log = make_log(self, height=200)
        sizer.Add(self.log, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)
        self.select()

    def current(self):
        return self.components[self.list.GetSelection()]

    def select(self) -> None:
        component = self.current()
        self.description.SetLabel(component.description)
        self.description.Wrap(max(self.GetSize().width - 24, 360))
        self.arg_label.SetLabel(component.arg_label or "argument: none")
        self.arg.SetValue(component.arg_default)
        self.arg.Enable(bool(component.arg_label))
        self.Layout()

    def execute(self, dry_run: bool) -> None:
        component = self.current()
        arg = self.arg.GetValue().strip() or None
        append_log(self.log, f"> {component.name}({arg!r}{', dry_run=True' if dry_run else ''})")

        def work() -> None:
            try:
                result = component.run(arg, dry_run=dry_run)
            except Exception as exc:  # the log must show every refusal of the OS
                wx.CallAfter(append_log, self.log, f"  error: {exc}")
                return
            wx.CallAfter(append_log, self.log, "  " + result.message.replace("\n", "\n  "))

        threading.Thread(target=work, name="lab8-gui", daemon=True).start()


class Lab8Frame(wx.Frame):
    def __init__(self, parent: wx.Window | None = None) -> None:
        super().__init__(parent, title="Lab 8", size=(1180, 760))
        apply_window_icon(self)
        root = wx.Panel(self)
        root.SetBackgroundColour(PAGE_BG)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(make_header(root, "Lab 8  Components that run other applications"), 0, wx.EXPAND)

        body = wx.BoxSizer(wx.HORIZONTAL)
        self.components = ComponentPanel(root)
        body.Add(self.components, 1, wx.EXPAND | wx.ALL, 8)
        launch = partial  # the buttons of the window are the user's explicit request: launching cases open the real applications
        self.cases = CasePanel(
            root,
            [
                ("components by importlib", cases.components_discovered),
                ("melody WAV", cases.melody_wav),
                ("current directory", cases.current_dir),
                ("file size", cases.file_size),
                ("empty file", cases.empty_file),
                ("dry runs", cases.dry_runs),
                ("Windows branch", cases.windows_branch),
                ("Linux branch", cases.linux_branch),
                ("launch Excel", launch(cases.launch_excel, True)),
                ("launch browser", launch(cases.launch_browser, True)),
                ("launch media player", launch(cases.launch_media_player, True)),
                ("Notepad: Hello World", launch(cases.launch_notepad_hello, True)),
                ("Notepad: new title", launch(cases.launch_notepad_title, True)),
            ],
        )
        body.Add(self.cases, 0, wx.EXPAND | wx.ALL, 8)
        layout.Add(body, 1, wx.EXPAND)
        root.SetSizer(layout)
        self.Centre()
