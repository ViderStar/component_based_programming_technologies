"""Checkable scenarios of Lab 7: PyTorch → ONNX → C#, cross-entropy, C# → Python and Python → C#."""

from __future__ import annotations

import math

import numpy as np

from lab7 import bridge, dotnet, iris

HANDOUT_FLOWER = (5.1, 3.5, 1.4, 0.2)  # the handout's sample, expected class 0 (Iris Setosa)


def dotnet_sdk() -> str:
    version = dotnet.sdk_version()
    built = [dotnet.build(project).name for project in dotnet.PROJECTS]
    return f".NET SDK {version} in {dotnet.require()}; built {', '.join(built)}"


def train_export() -> str:
    """The handout's train_and_export.py, plus the scaler saved for C#."""
    report = iris.train_and_export()
    iris.reset_session()
    if report.test_accuracy < 0.9 or report.last_loss > report.first_loss / 5:
        raise AssertionError(str(report))
    return str(report)


def onnx_graph() -> str:
    """input/output names and the dynamic batch axis survive the export; onnxruntime equals PyTorch."""
    graph = iris.describe_graph(iris.ensure_model())
    if graph["inputs"] != {iris.INPUT_NAME: ["batch_size", 4]} or graph["outputs"] != {iris.OUTPUT_NAME: ["batch_size", 3]}:
        raise AssertionError(graph)
    x, _y, torch_logits = iris.load_test()
    onnx_logits = iris.predict_logits(x)
    delta = float(np.abs(onnx_logits - torch_logits).max())
    if delta > 1e-4:
        raise AssertionError(f"onnxruntime differs from PyTorch by {delta}")
    return f"input{graph['inputs']['input']} → {'/'.join(graph['ops'])} → output{graph['outputs']['output']}, opset {graph['opset']}; onnxruntime vs PyTorch max |Δ| = {delta:.1e}"


def csharp_sample() -> str:
    """The handout's Program.cs: one flower, logits, ArgMax."""
    setosa = dotnet.run_json("IrisOnnxInference", *map(str, HANDOUT_FLOWER))
    virginica = dotnet.run_json("IrisOnnxInference", "6.7", "3.0", "5.2", "2.3")
    if setosa["predicted"] != 0 or virginica["predicted"] != 2:
        raise AssertionError((setosa["name"], virginica["name"]))
    logits = ", ".join(f"{value:.2f}" for value in setosa["logits"])
    return f"{list(HANDOUT_FLOWER)} → logits [{logits}] → {setosa['name']}; 6.7 3.0 5.2 2.3 → {virginica['name']} ({max(virginica['probabilities']):.1%}); .NET {setosa['runtime']}"


def csharp_matches_python() -> str:
    """The held-out rows in one C# Run (dynamic batch) give the logits of Python."""
    x, y, torch_logits = iris.load_test()
    report = dotnet.run_json("IrisOnnxInference", "--batch", str(iris.TEST_PATH))
    csharp_logits = np.array(report["logits"], dtype=np.float32)
    delta = float(np.abs(csharp_logits - iris.predict_logits(x)).max())
    delta_torch = float(np.abs(csharp_logits - torch_logits).max())
    if delta > 1e-5 or report["rows"] != len(y) or report["accuracy"] < 0.9:
        raise AssertionError((delta, report["rows"], report["accuracy"]))
    return f"{report['rows']} rows in one Run: accuracy {report['accuracy']:.0%}; C# vs onnxruntime Python max |Δ| = {delta:.1e}, vs PyTorch {delta_torch:.1e}"


def cross_entropy() -> str:
    """−ln p of the right class: by hand, by nn.CrossEntropyLoss, in C#; and its gradient p − y."""
    import torch
    import torch.nn.functional as F

    x, y, torch_logits = iris.load_test()
    by_hand = iris.cross_entropy(torch_logits, y)
    by_torch = float(F.cross_entropy(torch.tensor(torch_logits), torch.tensor(y)))
    by_csharp = dotnet.run_json("IrisOnnxInference", "--batch", str(iris.TEST_PATH))["cross_entropy"]
    if not (math.isclose(by_hand, by_torch, rel_tol=1e-5) and math.isclose(by_hand, by_csharp, rel_tol=1e-4)):
        raise AssertionError((by_hand, by_torch, by_csharp))

    logits = torch.tensor(torch_logits, requires_grad=True)
    F.cross_entropy(logits, torch.tensor(y), reduction="sum").backward()
    expected = torch.softmax(logits, 1).detach() - F.one_hot(torch.tensor(y), 3)
    if not torch.allclose(logits.grad, expected, atol=1e-6):
        raise AssertionError("the gradient of softmax + cross-entropy is not p − y")
    cat = {p: -math.log(p) for p in (0.99, 0.7, 0.01)}  # the handout's cat example
    return (
        f"test loss {by_hand:.4f} by hand = {by_torch:.4f} nn.CrossEntropyLoss = {by_csharp:.4f} C#; "
        f"∂L/∂z = p − y; −ln p: " + ", ".join(f"{p} → {value:.2f}" for p, value in cat.items())
    )


def session_reuse() -> str:
    """The handout's note: InferenceSession is heavy, create it once."""
    report = dotnet.run_json("IrisOnnxInference", "--batch", str(iris.TEST_PATH))
    ratio = report["new_session_us"] / report["reused_session_us"]
    if ratio < 5:
        raise AssertionError(report)
    return f"one row: {report['reused_session_us']:.0f} µs with one session, {report['new_session_us']:.0f} µs with a new session per call (×{ratio:.0f}); first session {report['session_ms']:.0f} ms"


def csharp_embeds_python() -> str:
    """C# → Python, way 1: Python.NET runs CPython inside the .NET process."""
    report = dotnet.run_json("PythonHost", "embed", env=dotnet.python_environment())["embed"]
    if report["numpy_mean"] != 2.0 or report["iris_name"] != "Iris Virginica" or not report["in_process"]:
        raise AssertionError(report)
    return (
        f"{report['python_dll']} (Python {report['python']}) in the .NET process, init {report['init_ms']:.0f} ms; "
        f"NumPy mean 2.0; “{report['greet']}”; lab7.iris → {report['iris_name']}; {report['python_error']}"
    )


def csharp_starts_python() -> str:
    """C# → Python, way 2: Process.Start(python script.py '<json>'), JSON back from stdout."""
    report = dotnet.run_json("PythonHost", "process", env=dotnet.python_environment())["process"]
    answer = report["answer"]
    if answer["sum"] != 60 or report["error_exit_code"] == 0:
        raise AssertionError(report)
    timings = ", ".join(f"{ms:.0f}" for ms in report["ms_per_call"])
    return f"sum 60 from pid {answer['pid']} (Python {answer['python']}); {timings} ms per call; bad JSON → exit {report['error_exit_code']}, stderr read"


def python_uses_dotnet() -> str:
    """Python → C#, example 1: System classes through `clr`."""
    runtime = bridge.load_runtime()
    result = bridge.standard_library()
    if result["sqrt_144"] != 12.0 or result["count"] != 2 or not result["same_process"]:
        raise AssertionError(result)
    return f"{runtime}; DateTime.Now {result['now']}; Math.Sqrt(144) = {result['sqrt_144']:g}; {result['list_type']} × {result['count']}"


def python_uses_own_dll() -> str:
    """Python → C#, example 2: Calculator from MyCSharpLib.dll."""
    result = bridge.calculator()
    if result["add"] != 42 or result["multiply"] != [15.0, 20.0, 35.0] or "DivideByZero" not in result["error"]:
        raise AssertionError(result)
    return (
        f"{result['assembly']}: Owner {result['owner']}, Add(15, 27) = {result['add']}, MultiplyArray → {result['multiply']}, "
        f"overloads {', '.join(result['overloads'])}; {result['error']}"
    )
