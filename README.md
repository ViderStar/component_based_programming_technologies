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
