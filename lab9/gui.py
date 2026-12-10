"""Lab 9 window: addition in Python and Cython, the integral of x² − x, the heat equation before and after."""

from __future__ import annotations

import ast
import threading
import time

import numpy as np
import wx

from lab9 import build, cases, heat, integrate
from ui.cases import CasePanel
from ui.theme import MUTED, PAGE_BG, TEXT, append_log, apply_window_icon, make_header, make_log, styled_button

ADDITION_PRESETS = (
    ("2 + 3", "2", "3"),
    ("1.5 + 2.5", "1.5", "2.5"),
    ("'a' + 'b'", "'a'", "'b'"),
    ("2³¹−1 + 1", "2147483647", "1"),
    ("2³¹ + 0", "2147483648", "0"),
)
PICTURE = 280  # side of a heat picture in the window, px


def _background(window: wx.Window, log: wx.TextCtrl, title: str, work, done) -> None:
    """Run the timing off the GUI thread."""

    def target() -> None:
        try:
            result = work()
        except Exception as exc:
            wx.CallAfter(append_log, log, f"{title}: {exc}")
            return
        if window:
            wx.CallAfter(done, result)

    threading.Thread(target=target, name="lab9-gui", daemon=True).start()


def _caption(parent: wx.Window, label: str) -> wx.StaticText:
    caption = wx.StaticText(parent, label=label)
    caption.SetFont(wx.Font(11, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
    return caption


def _dark_text(panel: wx.Window) -> None:
    """Dark text on the white panels also when macOS is in dark mode."""
    for child in panel.GetChildren():
        if isinstance(child, wx.StaticText) and child.GetForegroundColour() != MUTED:
            child.SetForegroundColour(TEXT)


def _table(parent: wx.Window, columns: tuple[tuple[str, int], ...], rows: int, height: int) -> wx.ListCtrl:
    table = wx.ListCtrl(parent, style=wx.LC_REPORT | wx.LC_SINGLE_SEL, size=(-1, height))
    for index, (title, width) in enumerate(columns):
        table.InsertColumn(index, title, width=width)
    for _ in range(rows):
        table.Append([""] * len(columns))
    return table


def _bitmap(field: np.ndarray) -> wx.Bitmap:
    image = heat.render(field).convert("RGB")
    wx_image = wx.Image(image.width, image.height, image.tobytes())
    return wx.Bitmap(wx_image.Scale(PICTURE, PICTURE, wx.IMAGE_QUALITY_HIGH))


def _parse(text: str):
    """A Python literal typed in the field: 2, 1.5, 'a'."""
    return ast.literal_eval(text.strip())


def _outcome(function, x, y) -> tuple[str, str]:
    try:
        value = function(x, y)
    except Exception as exc:
        return type(exc).__name__, str(exc)
    return repr(value), type(value).__name__


class AdditionPanel(wx.Panel):
    """x + y through four functions: Python, Cython without types, Cython int, Cython double."""

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        self.variants = [
            ("Python", cases.python_addition),
            ("Cython, no types", build.load("cython_addition").addition),
            ("Cython, int x, int y", build.load("cython_addition_typed").addition),
            ("Cython, double x, double y", build.load("cython_addition_typed").addition_double),
        ]
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "addition(x, y), Python literals"), 0, wx.ALL, 10)

        row = wx.BoxSizer(wx.HORIZONTAL)
        self.x = wx.TextCtrl(self, value="2147483647", size=(150, -1))
        self.y = wx.TextCtrl(self, value="1", size=(150, -1))
        for label, field in (("x", self.x), ("y", self.y)):
            row.Add(wx.StaticText(self, label=label), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
            row.Add(field, 0, wx.RIGHT, 14)
        add = styled_button(self, "Add")
        add.Bind(wx.EVT_BUTTON, lambda _e: self.add())
        row.Add(add, 0, wx.RIGHT, 6)
        timing = styled_button(self, "Time 1 000 000 calls", primary=False)
        timing.Bind(wx.EVT_BUTTON, lambda _e: self.time_calls())
        row.Add(timing)
        sizer.Add(row, 0, wx.LEFT | wx.RIGHT, 10)

        presets = wx.BoxSizer(wx.HORIZONTAL)
        for label, x, y in ADDITION_PRESETS:
            button = styled_button(self, label, primary=False)
            button.Bind(wx.EVT_BUTTON, lambda _e, a=x, b=y: self.set_operands(a, b))
            presets.Add(button, 0, wx.RIGHT, 6)
        sizer.Add(presets, 0, wx.ALL, 10)

        self.table = _table(self, (("version", 220), ("x + y", 190), ("type / error", 330), ("ns per call", 110)), len(self.variants), 150)
        for index, (name, _function) in enumerate(self.variants):
            self.table.SetItem(index, 0, name)
        sizer.Add(self.table, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)

        hint = wx.StaticText(self, label="An int in Cython is a C int: 1.5 becomes 1, 2³¹−1 + 1 wraps to −2³¹, 2³¹ and 'a' are refused. A double takes ints and floats.")
        hint.SetForegroundColour(MUTED)
        sizer.Add(hint, 0, wx.ALL, 10)
        self.log = make_log(self, height=120)
        sizer.Add(self.log, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)
        _dark_text(self)

    def set_operands(self, x: str, y: str) -> None:
        self.x.SetValue(x)
        self.y.SetValue(y)
        self.add()

    def operands(self):
        return _parse(self.x.GetValue()), _parse(self.y.GetValue())

    def add(self) -> None:
        try:
            x, y = self.operands()
        except (ValueError, SyntaxError):
            append_log(self.log, "write x and y as Python literals: 2, 1.5, 'a'")
            return
        for index, (_name, function) in enumerate(self.variants):
            value, detail = _outcome(function, x, y)
            self.table.SetItem(index, 1, value)
            self.table.SetItem(index, 2, detail)
            self.table.SetItem(index, 3, "")
        append_log(self.log, f"{x!r} + {y!r}")

    def time_calls(self) -> None:
        try:
            x, y = self.operands()
        except (ValueError, SyntaxError):
            return
        _background(self, self.log, "timing", lambda: self.measure(x, y), self.show_times)

    def measure(self, x, y, calls: int = 1_000_000) -> list[str]:
        """ns per call of every variant in a Python loop; '—' where the call fails."""
        out = []
        for _name, function in self.variants:
            try:
                function(x, y)
            except Exception:
                out.append("—")
                continue

            def loop(f=function) -> None:
                for _ in range(calls):
                    f(x, y)

            out.append(f"{cases.best_of(loop, 3) / calls * 1e9:.0f}")
        return out

    def show_times(self, times: list[str]) -> None:
        for index, value in enumerate(times):
            self.table.SetItem(index, 3, value)
        append_log(self.log, "ns per call, loop included: " + ", ".join(times))


class IntegratePanel(wx.Panel):
    """integrate_f(a, b, N) of five versions: values, errors, times."""

    SIZES = (10**3, 10**4, 10**5, 10**6, 10**7)

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "Left rectangles of f(x) = x² − x"), 0, wx.ALL, 10)

        row = wx.BoxSizer(wx.HORIZONTAL)
        self.a = wx.TextCtrl(self, value="0", size=(70, -1))
        self.b = wx.TextCtrl(self, value="2", size=(70, -1))
        for label, field in (("a", self.a), ("b", self.b)):
            row.Add(wx.StaticText(self, label=label), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
            row.Add(field, 0, wx.RIGHT, 14)
        row.Add(wx.StaticText(self, label="N"), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
        self.n = wx.Choice(self, choices=[f"{n:,}" for n in self.SIZES])
        self.n.SetSelection(3)
        row.Add(self.n, 0, wx.RIGHT, 14)
        run = styled_button(self, "Integrate")
        run.Bind(wx.EVT_BUTTON, lambda _e: self.run())
        row.Add(run)
        sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        self.table = _table(self, (("version", 230), ("integral", 120), ("error", 110), ("time", 110), ("faster than Python", 150)), 5, 170)
        sizer.Add(self.table, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)
        self.verdict = wx.StaticText(self, label="The integral over [0, 2] is 2/3. cdef and cpdef f are C calls; a Python f in a typed loop is not much faster than Python.")
        self.verdict.SetFont(wx.Font(12, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.verdict, 0, wx.ALL, 10)
        self.log = make_log(self, height=120)
        sizer.Add(self.log, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)
        _dark_text(self)

    def run(self) -> None:
        try:
            a, b = float(self.a.GetValue()), float(self.b.GetValue())
        except ValueError:
            append_log(self.log, "a and b must be numbers")
            return
        n = self.SIZES[self.n.GetSelection()]
        self.verdict.SetLabel("running…")
        _background(self, self.log, "integrate", lambda: self.measure(a, b, n), self.show)

    @staticmethod
    def measure(a: float, b: float, n: int) -> tuple[float, float, int, list[tuple[str, float, float]]]:
        exact = (b**3 / 3 - b**2 / 2) - (a**3 / 3 - a**2 / 2)
        rows = []
        for name, function in cases._integrators():
            started = time.perf_counter()
            value = function(a, b, n)
            first = time.perf_counter() - started
            seconds = min(first, cases.best_of(lambda f=function: f(a, b, n), 3)) if first < 0.5 else first
            rows.append((name, value, seconds))
        return a, b, n, [(*row, exact) for row in rows]

    def show(self, result) -> None:
        a, b, n, rows = result
        base = rows[0][2]
        for index, (name, value, seconds, exact) in enumerate(rows):
            self.table.SetItem(index, 0, name)
            self.table.SetItem(index, 1, f"{value:.6f}")
            self.table.SetItem(index, 2, f"{value - exact:+.1e}")
            self.table.SetItem(index, 3, cases._ms(seconds))
            self.table.SetItem(index, 4, f"x{base / seconds:.0f}")
        exact = rows[0][3]
        self.verdict.SetLabel(f"N = {n:,} on [{a:g}, {b:g}]: exact {exact:.6f}; Python {cases._ms(base)}, cpdef f {cases._ms(rows[-1][2])} (x{base / rows[-1][2]:.0f})")
        append_log(self.log, f"integrate_f({a:g}, {b:g}, {n:,}): " + "; ".join(f"{name} {cases._ms(seconds)}" for name, _v, seconds, _e in rows))
        self.Layout()


class HeatPanel(wx.Panel):
    """The substitute bottle.dat before and after N steps of the Python and of the Cython evolve."""

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "Heat equation, a = 0.5, dx = dy = 0.01, field 200 x 200"), 0, wx.ALL, 10)

        row = wx.BoxSizer(wx.HORIZONTAL)
        row.Add(wx.StaticText(self, label="steps"), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
        self.steps = wx.SpinCtrl(self, min=1, max=2000, initial=heat.TIMESTEPS, size=(90, -1))
        row.Add(self.steps, 0, wx.RIGHT, 14)
        self.run_button = styled_button(self, "Evolve in Python, Cython and NumPy")
        self.run_button.Bind(wx.EVT_BUTTON, lambda _e: self.run())
        row.Add(self.run_button)
        sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        pictures = wx.BoxSizer(wx.HORIZONTAL)
        self.pictures: list[wx.StaticBitmap] = []
        self.labels: list[wx.StaticText] = []
        for title in ("initial (bottle.dat)", "Python loops", "Cython"):
            column = wx.BoxSizer(wx.VERTICAL)
            bitmap = wx.StaticBitmap(self, bitmap=_bitmap(np.zeros((4, 4))), size=(PICTURE, PICTURE))
            label = wx.StaticText(self, label=title)
            label.SetForegroundColour(MUTED)
            column.Add(bitmap)
            column.Add(label, 0, wx.TOP, 4)
            pictures.Add(column, 0, wx.RIGHT, 14)
            self.pictures.append(bitmap)
            self.labels.append(label)
        sizer.Add(pictures, 0, wx.LEFT | wx.RIGHT, 10)

        self.table = _table(self, (("evolve", 230), ("time", 120), ("faster than Python", 150), ("max |Δ| from Python", 160)), 4, 125)
        sizer.Add(self.table, 0, wx.EXPAND | wx.ALL, 10)
        self.log = make_log(self, height=60)
        sizer.Add(self.log, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        self.SetSizer(sizer)
        _dark_text(self)
        self.show_initial()

    def show_initial(self) -> None:
        self.pictures[0].SetBitmap(_bitmap(cases.initial_field()))

    def run(self) -> None:
        steps = self.steps.GetValue()
        self.run_button.Disable()
        append_log(self.log, f"{steps} steps: Python loops take a few seconds…")
        _background(self, self.log, "heat", lambda: (steps, cases.heat_runs(steps)), self.show)

    def show(self, result) -> None:
        steps, runs = result
        self.run_button.Enable()
        python_field, python_s = runs["Python loops"]
        self.show_initial()
        self.pictures[1].SetBitmap(_bitmap(python_field))
        self.pictures[2].SetBitmap(_bitmap(runs["Cython"][0]))
        self.labels[1].SetLabel(f"Python loops, {steps} steps")
        self.labels[2].SetLabel(f"Cython, {steps} steps")
        for index, (name, (field, seconds)) in enumerate(runs.items()):
            self.table.SetItem(index, 0, name)
            self.table.SetItem(index, 1, cases._ms(seconds))
            self.table.SetItem(index, 2, f"x{python_s / seconds:.0f}")
            self.table.SetItem(index, 3, f"{np.abs(field - python_field).max():.1e}")
        append_log(self.log, f"{steps} steps: Python {cases._ms(python_s)}, Cython {cases._ms(runs['Cython'][1])}")
        self.Layout()


class Lab9Frame(wx.Frame):
    def __init__(self, parent: wx.Window | None = None) -> None:
        super().__init__(parent, title="Lab 9", size=(1280, 840))
        apply_window_icon(self)
        build.ensure_built()
        root = wx.Panel(self)
        root.SetBackgroundColour(PAGE_BG)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(make_header(root, "Lab 9  Cython: C types, cdef/cpdef, the heat equation"), 0, wx.EXPAND)

        body = wx.BoxSizer(wx.HORIZONTAL)
        self.notebook = wx.Notebook(root)
        self.addition = AdditionPanel(self.notebook)
        self.integral = IntegratePanel(self.notebook)
        self.heat = HeatPanel(self.notebook)
        self.notebook.AddPage(self.addition, "Addition")
        self.notebook.AddPage(self.integral, "Integral")
        self.notebook.AddPage(self.heat, "Heat equation")
        body.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 8)

        self.cases = CasePanel(
            root,
            [
                ("Cython build", cases.built),
                ("addition, no types", cases.addition_untyped),
                ("addition, C int / double", cases.addition_typed),
                ("addition, speed", cases.addition_speed),
                ("integral, values", cases.integrate_values),
                ("integral, speed", cases.integrate_speed),
                ("cdef vs cpdef", cases.cdef_vs_cpdef),
                ("heat, cProfile", cases.heat_profile),
                ("heat, Python vs Cython", cases.heat_speed),
                ("heat, annotation", cases.heat_annotation),
                ("pyximport", cases.pyximport_import),
            ],
        )
        body.Add(self.cases, 0, wx.EXPAND | wx.ALL, 8)
        layout.Add(body, 1, wx.EXPAND)
        root.SetSizer(layout)
        self.Centre()
