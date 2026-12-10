# Component-Based Programming Technologies

## Course

BSUIR course on components: serialize an object, send it over the network, call a remote module, assemble a GUI, inspect a class at runtime.

Supervisor: **Oleg German**, PhD, Associate Professor, ITAS.

Student: **Artsem Lebiadzevich**, year-2 MSc, FCSN, POIT, PI, 2026.

### Topics

| Area | What is covered |
| --- | --- |
| **Serialization** | pickle, JSON, sockets, WebP as bytes and base64 |
| **COM** | registration, activation, `IDispatch`, Office and HTML clients |
| **Python in the browser** | Brython: DOM from Python, numerical methods on a web page |
| **Python on the JVM** | Jython: Java classes from Python, Swing menu application |
| **Server pages** | JSP on Tomcat: JavaBeans, rates, an image, a translator, a site |
| **Streaming and voice** | `http.server` streams of images and WAV, recording, speech recognition, MFCC + SVM classifier |
| **Python ⇄ C#** | PyTorch → ONNX → ONNX Runtime in .NET, cross-entropy, Python.NET both ways, a process with JSON |
| **Components** | one module per component, found by `importlib`: Excel, browser, media player, Notepad, file size, empty file, current directory, window title |
| **Cython** | `.pyx` + `cythonize`, C types, `cdef`/`cpdef`, typed memoryviews, cProfile and `cython -a` |
| **Interfaces and adapters** | `zope.interface`: contracts, `@implementer`, `verifyObject`, adapters for legacy classes, a `Components` registry |
| **Remote calls** (extra) | XML-RPC vs REST and CGI |
| **GUI components** (extra) | wxPython: toolbar, WebView, calendar, Office, PDF |
| **Reflection** (extra) | `type()`, `inspect`, runtime methods, Java→Python |

### Goals

1. Serialize a custom object and an image, restore them in another process and over TCP.
2. Publish a calculator as a COM server and call it from a GUI, Excel and a web page.
3. Write a client site in Python (Brython): polynomial roots, linear-regression forecast, optimum of a function.
4. Mix Java and Python (Jython): use Java classes from Python, and draw two pictures and a sine wave from a Swing menu.
5. Write JSP pages on Tomcat: dollar and euro rates, a PNG drawn by a page, an English ⇄ Russian translator, a site sent through `PrintWriter`.
6. Stream images and WAV from `http.server`; record a question, recognize it, classify it on the server by MFCC and answer with a WAV.
7. Train a network in PyTorch, run it in C# through ONNX with the same scaler; call Python from C# and C# from Python.
8. Write eight components, one per module, that start Excel, a browser, a media player and Notepad, and work with files and window titles.
9. Speed up Python with Cython: typed addition, numerical integration with `cdef`/`cpdef`, the heat equation with memoryviews.
10. Describe contracts with `zope.interface`, adapt a legacy SMS class to `INotifier` and look adapters up in a registry.
11. Extras: call a function in another process, build a desktop app from wx widgets, inspect and change a class at runtime.

---

## Lab theory

### [Lab 1: Serialization and deserialization](labs_info/lab1_theory.md)

**Focus**: pickle / JSON, files, TCP, GUI snapshot, WebP and base64.

**Keywords**: byte stream, `dump`/`load`, length-prefix, data URL.

---

### [Lab 2: COM server](labs_info/lab2_theory.md)

**Focus**: calculator COM class, registration, out-of-process activation, clients (wx keypad, Excel, HTML).

**Keywords**: ProgID, CLSID, LocalServer32, `IDispatch`, HRESULT.

---

### [Lab 3: Brython](labs_info/lab3_theory.md)

**Focus**: Python scripts in an HTML page, DOM events, a canvas, the same numerical module in the browser and in CPython.

**Keywords**: `brython()`, `browser.document`, `bind`, `pythonpath`.

---

### [Lab 4: Jython](labs_info/lab4_theory.md)

**Focus**: Java ⇄ Python on the JVM, a Python subclass of a Java class, Swing menu, `paintComponent`, `PythonInterpreter`.

**Keywords**: `jython-standalone.jar`, `sys.path.append(jar)`, `JFrame`, `JMenuBar`, `Graphics2D`.

---

### [Lab 5: JSP](labs_info/lab5_theory.md)

**Focus**: JSP pages and JavaBeans on Tomcat, a war built with `javac` and `jar`, HTML and PNG answers.

**Keywords**: `<%! %>`, `<%= %>`, `jsp:useBean`, `scope="session"`, `ImageIO.write`, `response.getWriter()`.

---

### [Lab 6: Streaming voice server](labs_info/lab6_theory.md)

**Focus**: `http.server` streaming (PNG, `multipart/x-mixed-replace`, WAV with `Range`), microphone → WAV → speakers, speech to text, TTS dataset, MFCC + SVM intents.

**Keywords**: `wfile.write` in chunks, `206 Partial Content`, `sounddevice`, `recognize_google`, `librosa.feature.mfcc`, `SVC`.

---

### [Lab 7: Python ⇄ C#](labs_info/lab7_theory.md)

**Focus**: IrisNet in PyTorch → `iris_model.onnx` → `Microsoft.ML.OnnxRuntime`, scaler and types matched in C#, cross-entropy, Python.NET (CPython in .NET, CoreCLR in Python), `Process` + JSON.

**Keywords**: `torch.onnx.export`, `dynamic_shapes`, `InferenceSession`, `DenseTensor<float>`, `Py.GIL()`, `load("coreclr")`, `clr.AddReference`.

---

### [Lab 8: Components that run other applications](labs_info/lab8_theory.md)

**Focus**: one Python module per component with a common `Component.run(arg, dry_run)` interface found by `importlib`; Excel, browser, media player, Notepad (COM, ctypes `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW` on Windows; AppleScript for Excel, QuickTime Player and TextEdit on macOS), file size, empty file, current directory, window title; a melody WAV written with `wave`.

**Keywords**: `importlib`, `pkgutil.iter_modules`, `win32com.client.Dispatch`, `FindWindowExW`, `SendMessageW(WM_SETTEXT)`, `osascript`, `dry_run`.

---

### [Lab 9: Cython](labs_info/lab9_theory.md)

**Focus**: `.pyx` + `setup.py`/`cythonize`/`pyximport`; C types in `addition` (int cuts floats and wraps at 2³¹); `cdef` vs `cpdef` in numerical integration (×98); the heat equation with typed memoryviews, cProfile and `cython -a` (4.8 s → 4.2 ms).

**Keywords**: `cdef`, `cpdef`, `double[:, ::1]`, `boundscheck(False)`, `wraparound(False)`, `build_ext --inplace`.

---

### [Lab 10: Interfaces and adapters](labs_info/lab10_theory.md)

**Focus**: `zope.interface`: contracts (`Interface`, `Attribute`), `@implementer`, `verifyClass`/`verifyObject`, adapters for legacy classes (SMS `deliver`, `send_text`, `ExternalBot`), a `Components` registry with `getAdapter`/`queryAdapter`, named, multi and subscription adapters.

**Keywords**: `providedBy`, `implementedBy`, `registerAdapter(required=, provided=)`, `ComponentLookupError`, `adapter_hooks`.

---

### Lab 1 extras

Three more topics, kept next to Lab 1 in [`lab1/extras/`](lab1/extras/):

| Extra | Focus | Theory |
| --- | --- | --- |
| `rpc` | XML-RPC server, Python and Java clients | [theory](labs_info/lab1_extra_rpc_theory.md) |
| `wxui` | toolbar, browser, media, calendar, PDF, Word/Excel | [theory](labs_info/lab1_extra_wxui_theory.md) |
| `reflection` | dynamic `Student`, `inspect`, runtime methods, Java→Python bridge | [theory](labs_info/lab1_extra_reflection_theory.md) |

---

## How the labs connect

```
Lab 1: object ↔ bytes ↔ network
  ├──► extra rpc: bytes become a method call
  │      └──► extra reflection: method name is a string, resolved at runtime
  └──► Lab 2: the call goes to a registered component (COM)

extra wxui: GUI components used by every window
```

---

## Run

Python 3.12 is required (no wxPython wheels for 3.14 yet):

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_assets.py
python scripts/fetch_runtimes.py   # Brython for Lab 3, Jython jar for Lab 4, Tomcat 9 for Lab 5 (needs a JDK, e.g. Temurin 17), .NET SDK 10 for Lab 7
python main.py
```

| Command | Effect |
| --- | --- |
| `python main.py` | GUI launcher |
| `python main.py --lab 1` | CLI serialization + network |
| `python main.py --lab 1 --gui` | Lab 1 window only |
| `python main.py --lab 2` | CLI COM calculator: register, call, errors |
| `python main.py --lab 2 --gui` | Lab 2 window only |
| `python main.py --lab 3` | CLI Brython: numerics, site, the page in a headless browser |
| `python main.py --lab 3 --gui` | Lab 3 window: the site in a web view |
| `python main.py --lab 4` | CLI Jython: Java ⇄ Python examples, menu application checks |
| `python main.py --lab 4 --gui` | Lab 4 window: preview, buttons for the Swing windows |
| `python main.py --lab 5` | CLI JSP: build `lab5.war`, start Tomcat, check every page |
| `python main.py --lab 5 --gui` | Lab 5 window: the JSP application in a web view |
| `python main.py --lab 6` | CLI voice server: TTS dataset, classifier, streams, the dialog |
| `python main.py --lab 6 --gui` | Lab 6 window: record, play, ask the server, the web page |
| `python main.py --lab 7` | CLI Python ⇄ C#: train + export ONNX, C# inference, cross-entropy, both bridges |
| `python main.py --lab 7 --gui` | Lab 7 window: one flower in Python and C#, the four calls |
| `python -m lab7.iris` | train IrisNet and write `artifacts/lab7/iris_model.onnx` + `iris_scaler.json` |
| `python main.py --lab 8` | CLI components: discovery, file/dir components, dry runs, Windows/Linux branches (real launches only with `LAB8_LAUNCH=1`) |
| `python main.py --lab 8 --gui` | Lab 8 window: the 8 components with an argument field, Run / Dry run, cases |
| `LAB8_LAUNCH=1 python -m lab8.runner` | the same, opening Excel, Safari, QuickTime Player and TextEdit (each closed afterwards) |
| `python main.py --lab 9` | CLI Cython: addition, integral, heat equation, timings |
| `python main.py --lab 9 --gui` | Lab 9 window: addition in four versions, the integral for a chosen N, the heat field in Python and Cython |
| `python lab9/setup.py build_ext --inplace` | build the Cython extensions (`python -m lab9.build` does it only if a `.so` is stale) |
| `python -m lab9.heat` | the pure-Python heat script (`python -m cProfile -s cumtime -m lab9.heat`) |
| `python main.py --lab 10` | CLI interfaces and adapters: handout output, EmailNotifier, second legacy API, registry errors, zope5 transcript |
| `python main.py --lab 10 --gui` | Lab 10 window: send through the registry, adapter table, cases |
| `python -m lab10.lab_notifications` | the four lines of the handout |
| `python -m lab3.server` | serve the Brython site at `http://127.0.0.1:8030/` |
| `python -m lab5.server` | run Tomcat with Lab 5 at `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | run the voice server at `http://127.0.0.1:8050/` |
| `python -m lab6.client` | record 4 s, recognize, ask, play the answer (`--wav f.wav`, `--text "..."`) |
| `python main.py --extra rpc` | XML-RPC add/mul/inspect (`--gui` for the window) |
| `python main.py --extra wxui` | wxPython toolbar window |
| `python main.py --extra reflection` | reflection + bridge (`--gui` for the window) |
| `python main.py --all` | all CLI demos |
| `python -m lab1.reader artifacts/student.json` | “other app” for Lab 1 |
| `python -m unittest tests.test_labs -v` | tests |

Each lab window has a **Cases** list: **Run** or **All** covers the assignment.

Handouts: [`docs/`](docs/), [`1OKT_2026/`](1OKT_2026/), [`Lab_Brython/`](Lab_Brython/), [`Lab_Jython/`](Lab_Jython/), [`task8/`](task8/). Reports: [`reports/`](reports/) — PDF for [Lab 1](reports/lab1/lab1_report.pdf), [Lab 2](reports/lab2/lab2_report.pdf), [Lab 3](reports/lab3/lab3_report.pdf), [Lab 4](reports/lab4/lab4_report.pdf), [Lab 5](reports/lab5/lab5_report.pdf), [Lab 6](reports/lab6/lab6_report.pdf), [Lab 7](reports/lab7/lab7_report.pdf), [Lab 8](reports/lab8/lab8_report.pdf), [Lab 9](reports/lab9/lab9_report.pdf) and [Lab 10](reports/lab10/lab10_report.pdf).

Lab 4 runs the Jython scripts with `java -jar tools/jython-standalone-2.7.3.jar`; Java is looked up in `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` and `PATH` (override the jar with `JYTHON_JAR`, the browser for Lab 3 with `CHROME`). Lab 5 uses `tools/apache-tomcat-9.0.122` (override with `CATALINA_HOME`); Tomcat 8.5.5 of the handout cannot compile JSPs on JDK 17. Without Java or the jar the Lab 4 cases are skipped; without a Chromium-based browser only the page-in-a-browser cases of Lab 3 are.

## Sending an image (Lab 1)

- **pickle**: `Student.photo.data` is raw WebP bytes.
- **JSON**: `photo.data` is base64 plus `mime` and `filename`. Data URLs `data:image/webp;base64,...` are accepted.
- **Network**: 4-byte big-endian length + 8-byte format name + payload. Avoids the handout’s `recv(1024)` truncation.

## Voice (Lab 6)

- Text to speech: `say` on macOS (16 kHz WAV directly), pyttsx3 elsewhere. The first question builds 288 training WAVs and trains the classifier (about two minutes), then `artifacts/lab6/model.pkl` is reused.
- Recordings: `artifacts/lab6/client/` (window and CLI client), `artifacts/lab6/recordings/` (uploaded, browser). macOS asks for microphone access on the first recording.
- Speech recognition uses the free Google Web Speech API; offline, the recording itself is classified on the server.

## Python ⇄ C# (Lab 7)

- .NET SDK 10 (LTS) lives in `tools/dotnet` (or `DOTNET_ROOT`, or `dotnet` on `PATH`); the C# projects in `lab7/csharp/` are built into `artifacts/lab7/dotnet/` with `--artifacts-path`.
- `dotnet "artifacts/lab7/dotnet/bin/IrisOnnxInference/release/IrisOnnxInference.dll" 6.7 3.0 5.2 2.3` runs the model without Python; `--batch artifacts/lab7/iris_test.json` runs the test set.
- `PythonHost` embeds the interpreter of the venv: `lab7/dotnet.py` passes `PYTHONNET_PYDLL` (libpython3.12), `PYTHONHOME` and `PYTHONPATH`.

## Components (Lab 8)

- Every component supports `dry_run=True`: it returns the exact command or AppleScript and starts nothing; `system="Windows"` shows the Windows branch on a Mac.
- Real launches need `LAB8_LAUNCH=1`; an app the case started is closed afterwards, an app that was already running keeps running and only the case's own document is closed without saving. macOS may ask for Automation access the first time.
- The Windows branch (COM Excel, `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW`, `wmplayer.exe`) is written but was run only as dry-run text.

## Cython (Lab 9)

- Needs a C compiler (Xcode command-line tools on macOS). `lab9/build.py: ensure_built()` builds `lab9/*.pyx` into `lab9/*.so` (git-ignored) when missing or older than the `.pyx`; `.c` and `cython -a` HTML go to `artifacts/lab9/c`.
- `bottle.dat` of the handout is not provided: `lab9/heat.py` writes a substitute (200 × 200 bottle shape) to `artifacts/lab9/bottle.dat`.

## Interfaces and adapters (Lab 10)

- Only `zope.interface` is needed; the lecture parts that use `zope.component` run on a local `Components()` registry.
