# Lab 7 report

**Institution**  
Belarusian State University of Informatics and Radioelectronics

Faculty of Computer Systems and Networks (FCSN), POIT, group PI

**Lab 7 report**  
Course: Component-Based Programming Technologies

**Topic:** C# with Python: a neural network from PyTorch in .NET through ONNX, Python.NET both ways

| | |
| --- | --- |
| Author | Artsem Lebiadzevich, year-2 MSc, FCSN, POIT, PI |
| Supervisor | Oleg German, PhD, Associate Professor |
| Minsk | 2026 |

---

## 1. Goal

Study how a model trained in Python runs in C#: export to ONNX, inference with ONNX Runtime, matching preprocessing and types. Study cross-entropy as the loss of classification. Call Python from C# (Python.NET, a process) and C# from Python (pythonnet).

## 2. Work done

1. [`lab7/iris.py`](../lab7/iris.py): the handout's IrisNet (4 → 16 → ReLU → 3), Adam, 150 epochs, `CrossEntropyLoss`; features standardized, the scaler saved to `iris_scaler.json`; `torch.onnx.export` with a dynamic `batch_size` into one `iris_model.onnx`.
2. [`lab7/csharp/IrisOnnxInference`](../lab7/csharp/IrisOnnxInference/Program.cs): the handout's `Program.cs` with `Microsoft.ML.OnnxRuntime` 1.32: one flower → logits → ArgMax; `--batch` runs the test set in one `Run`, counts accuracy and cross-entropy, and times a reused session against a new one per call.
3. [`lab7/csharp/PythonHost`](../lab7/csharp/PythonHost/Program.cs): C# → Python by Python.NET (NumPy, a scope with Python code, the project's own `lab7.iris`, a Python exception) and by `Process` ([`script.py`](../lab7/python/script.py), JSON in argv and stdout, a failing call).
4. [`lab7/csharp/MyCSharpLib`](../lab7/csharp/MyCSharpLib/Calculator.cs) and [`lab7/bridge.py`](../lab7/bridge.py): Python → C#: `System.Math`, `DateTime`, `List<string>`, and the handout's `Calculator` from our DLL (array argument, overloads, a .NET exception).
5. [`lab7/dotnet.py`](../lab7/dotnet.py): finds the SDK, builds the projects with `--artifacts-path` (no `bin/obj` in the sources), runs them; `scripts/fetch_runtimes.py` fetches .NET SDK 10.0 LTS into `tools/dotnet` with a SHA-512 check.
6. Window `python main.py --lab 7 --gui`: a flower through the model in Python and C# side by side, four call buttons, 11 cases.

Theory: [`labs_info/lab7_theory.md`](../labs_info/lab7_theory.md). Handout: `lab7_Python_CSharp7DEC/Lecture_Python_CSharp7DEC.docx`.

![Lab 7 window](screenshots/lab7.png)

## 3. Differences from the handout

- torch 2.15 exports with `torch.export` by default: `dynamic_shapes={"x": {0: Dim("batch_size")}}` instead of the deprecated `dynamic_axes`; `external_data=False`, otherwise the weights go to a second file next to `.onnx`.
- The handout's own nuance is done, not only stated: StandardScaler in Python, the same `(x − mean) / scale` in C# from `iris_scaler.json`.
- `obj.DoWork[int](5)` in pythonnet selects a generic type parameter; an overload is selected with `obj.DoWork.Overloads[Double](5)`.
- `clr_loader` 0.3.1 accepts `dotnet_root` but lists runtimes without it, so an SDK outside `/usr/local/share/dotnet` and `PATH` is also passed in `DOTNET_ROOT`.
- C# formats numbers by the user's locale: under ru-RU `$"{2.5}"` gives `2,5`. Both programs set `InvariantCulture`.
- `Process`: `ArgumentList` instead of manual escaping of the JSON quotes; stderr is read in parallel with stdout (a full stderr pipe blocks the child); `PYTHONHOME` of the embedding is removed from the child's environment.
- On macOS `Runtime.PythonDLL` is `libpython3.12.dylib` of the interpreter; `PythonEngine.Shutdown()` works on .NET 10 with pythonnet 3.2.1.

## 4. Results

`python main.py --lab 7` prints:

```
dotnet_sdk -> .NET SDK 10.0.404 in ./tools/dotnet; built IrisOnnxInference.dll, MyCSharpLib.dll, PythonHost.dll
train_export -> 150 epochs in 6.7 s, loss 1.046 -> 0.052, accuracy train 98%, test 100%; iris_model.onnx 4.9 KiB
onnx_graph -> input['batch_size', 4] -> Gemm/Relu -> output['batch_size', 3], opset 20; onnxruntime vs PyTorch max |d| = 9.5e-07
csharp_sample -> [5.1, 3.5, 1.4, 0.2] -> logits [6.20, -2.46, -9.14] -> Iris Setosa; 6.7 3.0 5.2 2.3 -> Iris Virginica (99.9%); .NET 10.0.15
csharp_matches_python -> 30 rows in one Run: accuracy 100%; C# vs onnxruntime Python max |d| = 0.0e+00, vs PyTorch 9.5e-07
cross_entropy -> test loss 0.0338 by hand = 0.0338 nn.CrossEntropyLoss = 0.0338 C#; dL/dz = p - y; -ln p: 0.99 -> 0.01, 0.7 -> 0.36, 0.01 -> 4.61
session_reuse -> one row: 8 us with one session, 647 us with a new session per call (x80); first session 48 ms
csharp_embeds_python -> libpython3.12.dylib (Python 3.12.13) in the .NET process, init 102 ms; NumPy mean 2.0; "Hello, C#! Hello, C#!"; lab7.iris -> Iris Virginica; ZeroDivisionError: division by zero
csharp_starts_python -> sum 60 from pid 63267 (Python 3.12.13); 73, 34, 34 ms per call; bad JSON -> exit 1, stderr read
python_uses_dotnet -> .NET 10.0.15 (CoreCLR 10.0.15) in Python process 63245; DateTime.Now 08.12.2026 10:51; Math.Sqrt(144) = 12; System.Collections.Generic.List`1[System.String] x 2
python_uses_own_dll -> MyCSharpLib.dll: Owner Artem, Add(15, 27) = 42, MultiplyArray -> [15.0, 20.0, 35.0], overloads int 5, double 2.5, double 7; DivideByZeroException: division by zero in C#
```

| View | Picture |
| --- | --- |
| Window: Versicolor in Python and C#, 11/11 cases | [lab7.png](screenshots/lab7.png) |
| C# hosting Python and starting it as a process | [lab7_bridge.png](screenshots/lab7_bridge.png) |

## 5. Conclusions

ONNX makes the model a file that C# runs without Python: on the test rows C# gives the very logits of onnxruntime in Python and differs from PyTorch by 10⁻⁶. What the file does not carry — preprocessing, names of inputs, the float type — has to be repeated by hand, so the scaler is saved next to the model. A session is 80 times dearer than a run, so it is created once. For code that is not a model there are two bridges: Python.NET (one process, fast calls, shared GIL and crashes) and a process (35–75 ms a call, but isolated).

## 6. Control questions

1. **Why train in Python and run in C#?**  
   PyTorch and Keras are convenient for designing and training; .NET services need a fast, Python-free runtime. ONNX joins them.

2. **What must match between the export and the C# code?**  
   Input and output names, `float32` ↔ `DenseTensor<float>`, the tensor shape, and every preprocessing step (scaler).

3. **What does the dynamic axis give?**  
   A graph exported on a 1×4 sample accepts any batch N×4, so many rows go in one `Run`.

4. **What is cross-entropy and why is it used with softmax?**  
   −ln of the probability of the right class: small for confident right answers, large for confident wrong ones. With softmax its gradient is p − y, simple and free of vanishing.

5. **How does C# run Python code, and Python run C#?**  
   C#: Python.NET (`PythonEngine.Initialize`, `Py.GIL`, `Py.Import`) or `Process` with JSON. Python: pythonnet (`load("coreclr")`, `clr.AddReference`, `from Namespace import Class`).
