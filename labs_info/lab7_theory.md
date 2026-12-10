# Lab 7: Python ⇄ C#: ONNX models and Python.NET

## Terms

| Term | Meaning |
| --- | --- |
| ONNX | Open Neural Network Exchange: a model as a computation graph (operators + weights) in one protobuf file, independent of the framework |
| opset | the version of the ONNX operator set; here 20 (`Gemm`, `Relu`) |
| `torch.onnx.export` | traces the model on a sample input and writes the graph; since torch 2.9 the `torch.export` (dynamo) exporter is the default |
| dynamic axis | a dimension known only at run time (`batch_size`): `dynamic_shapes` in the new exporter, `dynamic_axes` in the old one |
| ONNX Runtime | Microsoft's engine that runs ONNX graphs; `onnxruntime` in Python, `Microsoft.ML.OnnxRuntime` in .NET |
| `InferenceSession` | loads and optimizes the graph; heavy, created once and reused |
| `DenseTensor<float>` | a C# tensor over a flat `float[]` with a shape; `float32` of NumPy |
| cross-entropy | H(y, ŷ) = −Σ yᵢ log ŷᵢ; with a one-hot y, the minus log-probability of the right class |
| Python.NET (`pythonnet`) | a bridge both ways: CPython inside .NET (`Python.Runtime`) and .NET inside CPython (`clr`) |
| GIL | the lock of CPython: C# takes it with `using (Py.GIL())` before touching Python objects |
| CoreCLR | the runtime of .NET 5+; `pythonnet.load("coreclr")` starts it inside Python |

## The three directions

```
train (Python)                             run (C#)
IrisNet (PyTorch) ── torch.onnx.export ──► iris_model.onnx ──► InferenceSession ──► logits ──► ArgMax
StandardScaler    ── mean, scale JSON ───► iris_scaler.json ─► (x − mean) / scale

C# ──► Python   Python.NET: PythonEngine.Initialize(), Py.Import("numpy"), scope.Exec(code)
                Process:    python script.py '{"numbers": [...]}' ──► JSON on stdout
Python ──► C#   pythonnet:  load("coreclr"); import clr; clr.AddReference("MyCSharpLib"); Calculator(...)
```

## What has to match between Python and C#

- Input and output names (`input`, `output`) — given by `input_names`/`output_names` at export.
- Types: `float32` in Python, `DenseTensor<float>` in C#.
- Preprocessing: the scaler of the training set is applied in C# with the same numbers.
- Shape: `[batch_size, 4]` with a dynamic first axis, so one `Run` takes the whole test set.

On the 30 held-out rows the C# logits equal the Python onnxruntime logits exactly and differ from PyTorch by 9.5·10⁻⁷.

## Cross-entropy

Softmax turns logits zᵢ into probabilities pᵢ = e^{zᵢ}/Σe^{zⱼ}; the loss is −ln p of the right class. Confident and right: −ln 0.99 = 0.01; unsure: −ln 0.7 = 0.36; confident and wrong: −ln 0.01 = 4.61. The gradient of softmax + cross-entropy by the logits is p − y, checked here with autograd.

## Choosing the bridge

| Way | Start | Isolation | Data |
| --- | --- | --- | --- |
| ONNX + OnnxRuntime | 50 ms per session, 8 µs per row | no Python at all at run time | tensors |
| Python.NET in C# | ~100 ms to start CPython once | none: one process, GIL | Python objects |
| `Process` | 35–75 ms per call | full: a crash stays in the child | JSON in argv / stdout |
| pythonnet in Python | CoreCLR once per process | none | .NET objects |
