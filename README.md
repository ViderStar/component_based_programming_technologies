![Cover: a Student object becomes 76 bytes of JSON and is sent as a 4-byte length, an 8-byte format name and the payload](.github/assets/cover.en.svg)

**English** · [Русский](README.ru.md) · [Беларуская](README.be.md)

<p align="center">
  <a href="reports/">Reports</a> ·
  <a href="labs_info/">Lab theory</a> ·
  <a href="docs/">Course materials</a> ·
  <a href="1OKT_2026/">Handouts 2026</a> ·
  <a href="lab1/extras/">Lab 1 extras</a>
</p>

Labs for the course **Component-Based Programming Technologies**, BSUIR master's programme (Faculty of Computer Systems and Networks, POIT, PI), 2026. Python 3.12 with wxPython windows and CLI runners; a few labs also use Java (Jython, JSP on Tomcat) and C# (.NET). The course goes from an object and its bytes to a call of a remote module: serialize an object and send it over the network, publish a COM server, mix Python with Java and C#, run other applications from components, speed up code with Cython, describe contracts with `zope.interface`, and inspect a class at runtime.

Supervisor: **Oleg German**, PhD, Associate Professor, ITAS. Student: **Artsem Lebiadzevich**.

## Labs

| № | Lab | What is inside | Documents |
| --- | --- | --- | --- |
| 1 | Serialization and deserialization | pickle and JSON, files, length-prefixed TCP, GUI form snapshot, WebP as bytes and base64 | [code](lab1/) · [theory](labs_info/lab1_theory.md) · [report](reports/lab1/lab1_report.pdf) |
| 2 | COM server | calculator COM class, registration, out-of-process activation, clients: wx keypad, Excel, HTML | [code](lab2/) · [theory](labs_info/lab2_theory.md) · [report](reports/lab2/lab2_report.pdf) |
| 3 | Brython | Python in a browser page: polynomial roots, linear-regression forecast, optimum of a function | [code](lab3/) · [theory](labs_info/lab3_theory.md) · [report](reports/lab3/lab3_report.pdf) |
| 4 | Jython | Java classes from Python, a Swing menu application with two pictures and a sine wave | [code](lab4/) · [theory](labs_info/lab4_theory.md) · [report](reports/lab4/lab4_report.pdf) |
| 5 | JSP | JSP pages and JavaBeans on Tomcat: rates, a PNG drawn by a page, a translator, a site | [code](lab5/) · [theory](labs_info/lab5_theory.md) · [report](reports/lab5/lab5_report.pdf) |
| 6 | Streaming voice server | `http.server` streams of images and WAV, recording, speech recognition, MFCC + SVM classifier | [code](lab6/) · [theory](labs_info/lab6_theory.md) · [report](reports/lab6/lab6_report.pdf) |
| 7 | Python ⇄ C# | PyTorch → ONNX → ONNX Runtime in .NET, cross-entropy, Python.NET both ways, a process with JSON | [code](lab7/) · [theory](labs_info/lab7_theory.md) · [report](reports/lab7/lab7_report.pdf) |
| 8 | Components that run applications | one module per component found by `importlib`: Excel, browser, media player, Notepad, file size, empty file, current directory, window title | [code](lab8/) · [theory](labs_info/lab8_theory.md) · [report](reports/lab8/lab8_report.pdf) |
| 9 | Cython | `.pyx` + `cythonize`, C types, `cdef`/`cpdef`, typed memoryviews, cProfile and `cython -a` | [code](lab9/) · [theory](labs_info/lab9_theory.md) · [report](reports/lab9/lab9_report.pdf) |
| 10 | Interfaces and adapters | `zope.interface`: contracts, `@implementer`, `verifyObject`, adapters for legacy classes, a `Components` registry | [code](lab10/) · [theory](labs_info/lab10_theory.md) · [report](reports/lab10/lab10_report.pdf) |

Extras next to Lab 1, in [`lab1/extras/`](lab1/extras/) (covered by the Lab 1 report):

| Extra | What is inside | Documents |
| --- | --- | --- |
| `rpc` | XML-RPC server, Python and Java clients, XML-RPC vs REST and CGI | [theory](labs_info/lab1_extra_rpc_theory.md) · [report](reports/lab1_extra_rpc_report.md) |
| `wxui` | wxPython: toolbar, WebView, calendar, Office, PDF | [theory](labs_info/lab1_extra_wxui_theory.md) · [report](reports/lab1_extra_wxui_report.md) |
| `reflection` | dynamic `Student`, `inspect`, runtime methods, Java → Python bridge | [theory](labs_info/lab1_extra_reflection_theory.md) · [report](reports/lab1_extra_reflection_report.md) |

Each report also exists as Markdown in [`reports/`](reports/) (`labN_report.md`) and as LaTeX source next to its PDF.

## Quick start

Python 3.12 is required (no wxPython wheels for 3.14 yet).

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_assets.py
python scripts/fetch_runtimes.py   # Brython (Lab 3), Jython jar (Lab 4), Tomcat 9 (Lab 5, needs a JDK), .NET SDK (Lab 7)
python main.py                     # GUI launcher
```

| Command | Effect |
| --- | --- |
| `python main.py --lab N` | CLI demo of lab `N` (1 to 10) |
| `python main.py --lab N --gui` | window of lab `N`; each window has a **Cases** list: **Run** or **All** covers the assignment |
| `python main.py --extra rpc` / `wxui` / `reflection` | a Lab 1 extra (`--gui` for the window) |
| `python main.py --all` | CLI demos of all labs and extras |
| `python -m lab3.server` | the Brython site at `http://127.0.0.1:8030/` |
| `python -m lab5.server` | Tomcat with the JSP application at `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | the voice server at `http://127.0.0.1:8050/` |
| `python -m lab7.iris` | train IrisNet and write `artifacts/lab7/iris_model.onnx` and `iris_scaler.json` |
| `LAB8_LAUNCH=1 python -m lab8.runner` | the components really start Excel, a browser, a media player and a text editor (without the variable: dry run) |
| `python lab9/setup.py build_ext --inplace` | build the Cython extensions |
| `python -m unittest tests.test_labs -v` | tests (`tests/test_lab8.py`, `test_lab9.py`, `test_lab10.py` cover the later labs) |

## Notes

- **Lab 1:** a TCP message is a 4-byte big-endian length, an 8-byte format name and the payload, so the handout's `recv(1024)` truncation cannot happen. In JSON a photo is base64 with `mime` and `filename`.
- **Lab 4, Lab 5:** Java is looked up in `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` and `PATH`; Tomcat 9 is used because Tomcat 8.5 of the handout cannot compile JSPs on JDK 17. Without Java the Lab 4 cases are skipped.
- **Lab 6:** the first question builds a TTS training set and trains the classifier (about two minutes); speech recognition uses the free Google Web Speech API.
- **Lab 8:** the Windows branch (COM Excel, `FindWindowW`/`WM_SETTEXT`, `wmplayer.exe`) was run only as dry-run text; on macOS real launches go through AppleScript.
- **Lab 9:** needs a C compiler; `bottle.dat` of the handout is not provided, `lab9/heat.py` writes a substitute.

## More details

Course goals:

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

How the labs connect:

```
Lab 1: object ↔ bytes ↔ network
  ├──► extra rpc: bytes become a method call
  │      └──► extra reflection: method name is a string, resolved at runtime
  └──► Lab 2: the call goes to a registered component (COM)

extra wxui: GUI components used by every window
```

<details>
<summary>Theory per lab: focus and keywords</summary>

- **[Lab 1](labs_info/lab1_theory.md).** Focus: pickle / JSON, files, TCP, GUI snapshot, WebP and base64. Keywords: byte stream, `dump`/`load`, length-prefix, data URL.
- **[Lab 2](labs_info/lab2_theory.md).** Focus: calculator COM class, registration, out-of-process activation, clients (wx keypad, Excel, HTML). Keywords: ProgID, CLSID, LocalServer32, `IDispatch`, HRESULT.
- **[Lab 3](labs_info/lab3_theory.md).** Focus: Python scripts in an HTML page, DOM events, a canvas, the same numerical module in the browser and in CPython. Keywords: `brython()`, `browser.document`, `bind`, `pythonpath`.
- **[Lab 4](labs_info/lab4_theory.md).** Focus: Java ⇄ Python on the JVM, a Python subclass of a Java class, Swing menu, `paintComponent`, `PythonInterpreter`. Keywords: `jython-standalone.jar`, `sys.path.append(jar)`, `JFrame`, `JMenuBar`, `Graphics2D`.
- **[Lab 5](labs_info/lab5_theory.md).** Focus: JSP pages and JavaBeans on Tomcat, a war built with `javac` and `jar`, HTML and PNG answers. Keywords: `<%! %>`, `<%= %>`, `jsp:useBean`, `scope="session"`, `ImageIO.write`, `response.getWriter()`.
- **[Lab 6](labs_info/lab6_theory.md).** Focus: `http.server` streaming (PNG, `multipart/x-mixed-replace`, WAV with `Range`), microphone → WAV → speakers, speech to text, TTS dataset, MFCC + SVM intents. Keywords: `wfile.write` in chunks, `206 Partial Content`, `sounddevice`, `recognize_google`, `librosa.feature.mfcc`, `SVC`.
- **[Lab 7](labs_info/lab7_theory.md).** Focus: IrisNet in PyTorch → `iris_model.onnx` → `Microsoft.ML.OnnxRuntime`, scaler and types matched in C#, cross-entropy, Python.NET (CPython in .NET, CoreCLR in Python), `Process` + JSON. Keywords: `torch.onnx.export`, `dynamic_shapes`, `InferenceSession`, `DenseTensor<float>`, `Py.GIL()`, `load("coreclr")`, `clr.AddReference`.
- **[Lab 8](labs_info/lab8_theory.md).** Focus: one Python module per component with a common `Component.run(arg, dry_run)` interface found by `importlib`; Excel, browser, media player, Notepad (COM and ctypes `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW` on Windows; AppleScript for Excel, QuickTime Player and TextEdit on macOS), file size, empty file, current directory, window title; a melody WAV written with `wave`. Keywords: `importlib`, `pkgutil.iter_modules`, `win32com.client.Dispatch`, `FindWindowExW`, `SendMessageW(WM_SETTEXT)`, `osascript`, `dry_run`.
- **[Lab 9](labs_info/lab9_theory.md).** Focus: `.pyx` + `setup.py`/`cythonize`/`pyximport`; C types in `addition` (int cuts floats and wraps at 2³¹); `cdef` vs `cpdef` in numerical integration (×98); the heat equation with typed memoryviews, cProfile and `cython -a` (4.8 s → 4.2 ms). Keywords: `cdef`, `cpdef`, `double[:, ::1]`, `boundscheck(False)`, `wraparound(False)`, `build_ext --inplace`.
- **[Lab 10](labs_info/lab10_theory.md).** Focus: `zope.interface`: contracts (`Interface`, `Attribute`), `@implementer`, `verifyClass`/`verifyObject`, adapters for legacy classes (SMS `deliver`, `send_text`, `ExternalBot`), a `Components` registry with `getAdapter`/`queryAdapter`, named, multi and subscription adapters. Keywords: `providedBy`, `implementedBy`, `registerAdapter(required=, provided=)`, `ComponentLookupError`, `adapter_hooks`.

</details>

<details>
<summary>All run commands</summary>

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
| `python -m lab1.reader artifacts/student.json` | "other app" for Lab 1 |
| `python -m unittest tests.test_labs -v` | tests |

</details>

Handouts: [`docs/`](docs/), [`1OKT_2026/`](1OKT_2026/). Lab 4 runs the Jython scripts with `java -jar tools/jython-standalone-2.7.3.jar`; Java is looked up in `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` and `PATH` (override the jar with `JYTHON_JAR`, the browser for Lab 3 with `CHROME`). Lab 5 uses `tools/apache-tomcat-9.0.122` (override with `CATALINA_HOME`); Tomcat 8.5.5 of the handout cannot compile JSPs on JDK 17. Without Java or the jar the Lab 4 cases are skipped; without a Chromium-based browser only the page-in-a-browser cases of Lab 3 are. `python scripts/fetch_runtimes.py` needs a JDK (for example Temurin 17) for Tomcat and fetches .NET SDK 10 for Lab 7.

Sending an image (Lab 1):

- **pickle**: `Student.photo.data` is raw WebP bytes.
- **JSON**: `photo.data` is base64 plus `mime` and `filename`. Data URLs `data:image/webp;base64,...` are accepted.
- **Network**: 4-byte big-endian length + 8-byte format name + payload. Avoids the handout's `recv(1024)` truncation.

Voice (Lab 6):

- Text to speech: `say` on macOS (16 kHz WAV directly), pyttsx3 elsewhere. The first question builds 288 training WAVs and trains the classifier (about two minutes), then `artifacts/lab6/model.pkl` is reused.
- Recordings: `artifacts/lab6/client/` (window and CLI client), `artifacts/lab6/recordings/` (uploaded, browser). macOS asks for microphone access on the first recording.
- Speech recognition uses the free Google Web Speech API; offline, the recording itself is classified on the server.

Python ⇄ C# (Lab 7):

- .NET SDK 10 (LTS) lives in `tools/dotnet` (or `DOTNET_ROOT`, or `dotnet` on `PATH`); the C# projects in `lab7/csharp/` are built into `artifacts/lab7/dotnet/` with `--artifacts-path`.
- `dotnet "artifacts/lab7/dotnet/bin/IrisOnnxInference/release/IrisOnnxInference.dll" 6.7 3.0 5.2 2.3` runs the model without Python; `--batch artifacts/lab7/iris_test.json` runs the test set.
- `PythonHost` embeds the interpreter of the venv: `lab7/dotnet.py` passes `PYTHONNET_PYDLL` (libpython3.12), `PYTHONHOME` and `PYTHONPATH`.

Components (Lab 8):

- Every component supports `dry_run=True`: it returns the exact command or AppleScript and starts nothing; `system="Windows"` shows the Windows branch on a Mac.
- Real launches need `LAB8_LAUNCH=1`; an app the case started is closed afterwards, an app that was already running keeps running and only the case's own document is closed without saving. macOS may ask for Automation access the first time.
- The Windows branch (COM Excel, `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW`, `wmplayer.exe`) is written but was run only as dry-run text.

Cython (Lab 9):

- Needs a C compiler (Xcode command-line tools on macOS). `lab9/build.py: ensure_built()` builds `lab9/*.pyx` into `lab9/*.so` (git-ignored) when missing or older than the `.pyx`; `.c` and `cython -a` HTML go to `artifacts/lab9/c`.
- `bottle.dat` of the handout is not provided: `lab9/heat.py` writes a substitute (200 × 200 bottle shape) to `artifacts/lab9/bottle.dat`.

Interfaces and adapters (Lab 10): only `zope.interface` is needed; the lecture parts that use `zope.component` run on a local `Components()` registry.

## Layout

```
main.py            entry point: launcher, CLI runners, extras
lab1/ … lab10/     one package per lab (runner.py, cases.py, gui.py, lab code)
lab1/extras/       rpc, wxui, reflection
ui/                GUI launcher
helpers/ configs/  shared helpers and paths
scripts/           make_assets, fetch_runtimes, screenshots
tests/             unit tests
labs_info/         theory per lab
reports/           reports: Markdown, LaTeX, PDF, screenshots
docs/ 1OKT_2026/   course handouts
assets/            samples and icons
```
