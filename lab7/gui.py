"""Lab 7 window: one flower through the ONNX model in Python and in C#, and the four Python ⇄ C# calls."""

from __future__ import annotations

import json
import threading

import numpy as np
import wx

from lab7 import bridge, cases, dotnet, iris
from ui.cases import CasePanel
from ui.theme import MUTED, PAGE_BG, append_log, apply_window_icon, make_header, make_log, styled_button

PRESETS = {
    "Setosa": (5.1, 3.5, 1.4, 0.2),
    "Versicolor": (6.4, 3.2, 4.5, 1.5),
    "Virginica": (6.7, 3.0, 5.2, 2.3),
}


def _background(window: wx.Window, log: wx.TextCtrl, title: str, work, done) -> None:
    """Run the model, dotnet and pythonnet work off the GUI thread."""

    def target() -> None:
        try:
            result = work()
        except Exception as exc:
            wx.CallAfter(append_log, log, f"{title}: {exc}")
            return
        if window:
            wx.CallAfter(done, result)

    threading.Thread(target=target, name="lab7-gui", daemon=True).start()


def _caption(parent: wx.Window, label: str) -> wx.StaticText:
    caption = wx.StaticText(parent, label=label)
    caption.SetFont(wx.Font(11, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
    return caption


class IrisPanel(wx.Panel):
    """Four measurements → logits and probabilities from onnxruntime (Python) and OnnxRuntime (C#)."""

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "Flower, cm"), 0, wx.ALL, 10)

        grid = wx.FlexGridSizer(cols=2, vgap=6, hgap=12)
        self.inputs: list[wx.SpinCtrlDouble] = []
        for label, value in zip(iris.FEATURES, PRESETS["Virginica"]):
            grid.Add(wx.StaticText(self, label=label), 0, wx.ALIGN_CENTER_VERTICAL)
            spin = wx.SpinCtrlDouble(self, min=0.0, max=10.0, inc=0.1, initial=value, size=(110, -1))
            spin.SetDigits(1)
            self.inputs.append(spin)
            grid.Add(spin)
        sizer.Add(grid, 0, wx.LEFT | wx.RIGHT, 14)

        row = wx.BoxSizer(wx.HORIZONTAL)
        for name, values in PRESETS.items():
            button = styled_button(self, name, primary=False)
            button.Bind(wx.EVT_BUTTON, lambda _e, v=values: self.set_flower(v, predict=True))
            row.Add(button, 0, wx.RIGHT, 6)
        predict = styled_button(self, "Predict in Python and C#")
        predict.Bind(wx.EVT_BUTTON, lambda _e: self.predict())
        row.Add(predict, 0, wx.LEFT, 12)
        sizer.Add(row, 0, wx.ALL, 10)

        self.table = wx.ListCtrl(self, style=wx.LC_REPORT | wx.LC_SINGLE_SEL, size=(-1, 110))
        for index, (title, width) in enumerate(
            (("class", 150), ("logit, Python", 110), ("p, Python", 90), ("logit, C#", 110), ("p, C#", 90))
        ):
            self.table.InsertColumn(index, title, width=width)
        for name in iris.CLASS_NAMES:
            self.table.Append([name, "", "", "", ""])
        sizer.Add(self.table, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)

        self.verdict = wx.StaticText(self, label="Press Predict: the same iris_model.onnx runs in onnxruntime (Python) and in C#.")
        self.verdict.SetFont(wx.Font(13, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.verdict, 0, wx.ALL, 10)
        hint = wx.StaticText(self, label="PyTorch → torch.onnx.export → iris_model.onnx + iris_scaler.json → Microsoft.ML.OnnxRuntime in .NET")
        hint.SetForegroundColour(MUTED)
        sizer.Add(hint, 0, wx.LEFT | wx.RIGHT, 10)
        self.log = make_log(self, height=120)
        sizer.Add(self.log, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)

    def flower(self) -> list[float]:
        return [round(spin.GetValue(), 2) for spin in self.inputs]

    def set_flower(self, values, predict: bool = False) -> None:
        for spin, value in zip(self.inputs, values):
            spin.SetValue(value)
        if predict:
            self.predict()

    def predict(self) -> None:
        flower = self.flower()
        self.verdict.SetLabel("running…")

        def work() -> tuple[list[float], np.ndarray, dict]:
            python_logits = iris.predict_logits([flower])[0]
            csharp = dotnet.run_json("IrisOnnxInference", *map(str, flower))
            return flower, python_logits, csharp

        _background(self, self.log, "predict", work, self.show)

    def show(self, result: tuple[list[float], np.ndarray, dict]) -> None:
        flower, python_logits, csharp = result
        python_p = iris.softmax(python_logits)
        for row in range(3):
            self.table.SetItem(row, 1, f"{python_logits[row]:.3f}")
            self.table.SetItem(row, 2, f"{python_p[row]:.1%}")
            self.table.SetItem(row, 3, f"{csharp['logits'][row]:.3f}")
            self.table.SetItem(row, 4, f"{csharp['probabilities'][row]:.1%}")
        winner = int(np.argmax(python_logits))
        self.table.Select(winner)
        delta = float(np.abs(np.array(csharp["logits"]) - python_logits).max())
        same = "the same" if winner == csharp["predicted"] else f"{iris.CLASS_NAMES[winner]} in Python"
        self.verdict.SetLabel(f"C#: {csharp['name']} ({max(csharp['probabilities']):.1%}), Python: {same}; max |Δ logit| = {delta:.1e}")
        append_log(self.log, f"{flower} → {csharp['name']}; C# session {csharp['session_ms']:.0f} ms, Run {csharp['run_ms']:.2f} ms, .NET {csharp['runtime']}")
        self.Layout()


class BridgePanel(wx.Panel):
    """Python → C# with clr, C# → Python with Python.NET and with Process."""

    CALLS = (
        ("Python → .NET: System", "python_uses_dotnet"),
        ("Python → MyCSharpLib.dll", "python_uses_own_dll"),
        ("C# → Python: Python.NET", "embed"),
        ("C# → Python: Process", "process"),
    )

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "Calls across the boundary"), 0, wx.ALL, 10)
        row = wx.BoxSizer(wx.HORIZONTAL)
        for label, key in self.CALLS:
            button = styled_button(self, label, primary=key in ("python_uses_own_dll", "embed"))
            button.Bind(wx.EVT_BUTTON, lambda _e, k=key, t=label: self.call(k, t))
            row.Add(button, 0, wx.RIGHT, 6)
        sizer.Add(row, 0, wx.LEFT | wx.RIGHT, 10)
        hint = wx.StaticText(
            self,
            label="clr + pythonnet.load('coreclr') runs .NET inside this Python; PythonHost.dll runs this Python inside .NET or starts it as a process.",
        )
        hint.SetForegroundColour(MUTED)
        sizer.Add(hint, 0, wx.ALL, 10)
        self.output = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        self.output.SetFont(wx.Font(11, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.output, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)

    def call(self, key: str, title: str) -> None:
        self.output.SetValue(f"{title}…")

        def work() -> object:
            if key == "python_uses_dotnet":
                return {"runtime": bridge.load_runtime(), **bridge.standard_library()}
            if key == "python_uses_own_dll":
                return bridge.calculator()
            return dotnet.run("PythonHost", key, env=dotnet.python_environment()).stdout

        def done(result: object) -> None:
            text = result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False, default=str)
            self.output.SetValue(f"{title}\n\n{text}")

        _background(self, self.output, title, work, done)


class Lab7Frame(wx.Frame):
    def __init__(self, parent: wx.Window | None = None) -> None:
        super().__init__(parent, title="Lab 7", size=(1280, 820))
        apply_window_icon(self)
        root = wx.Panel(self)
        root.SetBackgroundColour(PAGE_BG)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(make_header(root, "Lab 7  Python ⇄ C#: ONNX and Python.NET"), 0, wx.EXPAND)

        body = wx.BoxSizer(wx.HORIZONTAL)
        self.notebook = wx.Notebook(root)
        self.iris = IrisPanel(self.notebook)
        self.bridges = BridgePanel(self.notebook)
        self.notebook.AddPage(self.iris, "Iris in C#")
        self.notebook.AddPage(self.bridges, "Python ⇄ C#")
        body.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 8)

        self.cases = CasePanel(
            root,
            [
                (".NET SDK + build", cases.dotnet_sdk),
                ("train + export ONNX", cases.train_export),
                ("ONNX graph", cases.onnx_graph),
                ("C#: handout flower", cases.csharp_sample),
                ("C# = Python on test rows", cases.csharp_matches_python),
                ("cross-entropy", cases.cross_entropy),
                ("session reuse", cases.session_reuse),
                ("C# → Python.NET", cases.csharp_embeds_python),
                ("C# → Python process", cases.csharp_starts_python),
                ("Python → .NET System", cases.python_uses_dotnet),
                ("Python → MyCSharpLib", cases.python_uses_own_dll),
            ],
        )
        body.Add(self.cases, 0, wx.EXPAND | wx.ALL, 8)
        layout.Add(body, 1, wx.EXPAND)
        root.SetSizer(layout)
        self.Centre()
