"""Real window screenshots for the reports (macOS): `screencapture -l <window id>` per frame."""

from __future__ import annotations

import ctypes
import subprocess
import sys
from pathlib import Path

import wx

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SHOTS = ROOT / "reports" / "screenshots"


def window_number(frame: wx.Frame) -> int:
    objc = ctypes.cdll.LoadLibrary("/usr/lib/libobjc.A.dylib")
    objc.sel_registerName.restype = ctypes.c_void_p
    objc.objc_msgSend.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    objc.objc_msgSend.restype = ctypes.c_void_p
    window = objc.objc_msgSend(frame.GetHandle(), objc.sel_registerName(b"window"))
    objc.objc_msgSend.restype = ctypes.c_long
    return objc.objc_msgSend(window, objc.sel_registerName(b"windowNumber"))


def settle(ms: int = 600) -> None:
    for _ in range(ms // 50):
        wx.Yield()
        wx.MilliSleep(50)


def shoot(frame: wx.Frame, name: str) -> None:
    settle()
    target = SHOTS / name
    subprocess.run(["screencapture", "-x", "-o", "-l", str(window_number(frame)), str(target)], check=True)
    print(f"capture {name} ({target.stat().st_size} bytes)")


def shoot_launcher() -> None:
    from ui.launcher import LauncherFrame

    launcher = LauncherFrame()
    launcher.Show()
    shoot(launcher, "launcher.png")
    launcher.Destroy()


def shoot_labs_1_2() -> None:
    import lab2.gui as lab2_gui
    from lab1.extras.reflection.gui import ReflectionFrame
    from lab1.extras.rpc.gui import RpcFrame
    from lab1.gui import Lab1Frame
    from lab2 import cases as lab2_cases
    from lab2.web import WebServer

    lab1 = Lab1Frame()
    lab1.Show()
    for index in range(5):  # the sixth case opens a second window
        lab1.cases.run_index(index)
    shoot(lab1, "lab1.png")
    lab1.Close()

    lab2_gui.open_excel = lambda path: "Microsoft Excel"  # do not launch Excel while shooting
    lab2_cases._WEB = WebServer(port=18022)  # the default port may be taken by a running window
    lab2_cases._WEB.start()
    lab2 = lab2_gui.Lab2Frame()
    lab2.Show()
    for index in range(len(lab2.cases._cases)):
        lab2.cases.run_index(index)
    lab2.book.ChangeSelection(0)
    shoot(lab2, "lab2.png")
    lab2.keypad.clear()
    for key in ("1", "÷", "0", "="):
        lab2.keypad.press(key)
    shoot(lab2, "lab2_error.png")
    lab2.book.ChangeSelection(1)
    shoot(lab2, "lab2_com.png")
    lab2.book.ChangeSelection(2)
    lab2._load_page()
    settle(1500)
    if lab2.browser is not None:
        lab2.browser.RunScript("calculate()")
    shoot(lab2, "lab2_html.png")
    lab2.Close()

    for factory, name in ((RpcFrame, "lab1_extra_rpc.png"), (ReflectionFrame, "lab1_extra_reflection.png")):
        frame = factory()
        frame.Show()
        for index in range(len(frame.cases._cases) if hasattr(frame, "cases") else 0):
            frame.cases.run_index(index)
        shoot(frame, name)
        frame.Close()
    settle(200)




def shoot_lab3() -> None:
    """The Brython window: one shot per tab of the site, all cases passed."""
    from lab3 import cases
    from lab3.gui import Lab3Frame

    frame = Lab3Frame()
    frame.Show()
    settle(2500)  # Brython compiles the page in the web view
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    shoot(frame, "lab3.png")
    for name, page, query in (
        ("lab3_regression.png", "index.html", "?tab=regression"),
        ("lab3_optimum.png", "index.html", "?tab=optimum"),
        ("lab3_examples.png", "examples.html", ""),
    ):
        frame.open_page(page, query)
        settle(2500)
        shoot(frame, name)
    frame.Close()
    cases.stop_server()


def shoot_lab4() -> None:
    """The Jython window, plus the Swing content rendered by the lab itself (no screen needed)."""
    from lab4 import runtime
    from lab4.gui import Lab4Frame

    frame = Lab4Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    frame.preview("sine")
    shoot(frame, "lab4.png")
    frame.Close()
    for name, view, popup in (
        ("lab4_picture1.png", "picture1", None),
        ("lab4_picture2.png", "picture2", None),
        ("lab4_sine.png", "sine", None),
        ("lab4_menu.png", "sine", "Draw"),
    ):
        args = ["--snapshot", str(SHOTS / name), "--view", view, "--frame"] + (["--popup", popup] if popup else [])
        runtime.run_jython("menu_app.py", *args)
        print(f"render {name}")


def shoot_lab5() -> None:
    """The JSP window on Tomcat: all cases passed, then one shot per task page."""
    from lab5 import cases
    from lab5.gui import Lab5Frame

    frame = Lab5Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    frame.open_page("index.jsp")
    settle(1500)
    shoot(frame, "lab5.png")
    for name, page, query in (
        ("lab5_currency.png", "rate.jsp", "?name=%D0%B5%D0%B2%D1%80%D0%BE"),
        ("lab5_image.png", "image.html", ""),
        ("lab5_translator.png", "translate.jsp", "?word=%D1%83%D0%BD%D0%B8%D0%B2%D0%B5%D1%80%D1%81%D0%B8%D1%82%D0%B5%D1%82"),
        ("lab5_site.png", "site.jsp", "?page=labs"),
    ):
        frame.open_page(page, query)
        settle(1500)
        shoot(frame, name)
    frame.Close()
    cases.stop_server()


def shoot_lab6() -> None:
    """The voice window: all cases, a recording asked by voice with the picture answer; then the web page."""
    from lab6 import cases, voice
    from lab6.client import new_recording_path
    from lab6.gui import Lab6Frame

    frame = Lab6Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    wav = voice.text_to_wav("show me a picture", new_recording_path(), voice="Daniel")  # a voice in place of the microphone
    frame.voice.refresh_recordings(select=wav)
    frame.voice._show(cases.client().converse(wav))
    voice.stop_playback()
    settle(1500)
    shoot(frame, "lab6.png")
    frame.notebook.SetSelection(1)
    if frame.browser is not None:
        frame.browser.RunScript("document.getElementById('text').value = 'play some music'; document.getElementById('ask').requestSubmit();")
    settle(6000)
    shoot(frame, "lab6_web.png")
    frame.Close()
    cases.stop_server()


def shoot_lab7() -> None:
    """Python ⇄ C# window: all cases, a flower through the model in both languages; then C# hosting Python."""
    from lab7 import dotnet, iris
    from lab7.gui import PRESETS, Lab7Frame

    frame = Lab7Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    flower = list(PRESETS["Versicolor"])
    frame.iris.set_flower(flower)
    frame.iris.show((flower, iris.predict_logits([flower])[0], dotnet.run_json("IrisOnnxInference", *map(str, flower))))
    shoot(frame, "lab7.png")
    frame.notebook.SetSelection(1)
    stdout = dotnet.run("PythonHost", env=dotnet.python_environment()).stdout
    frame.bridges.output.SetValue("C# → Python: Python.NET and Process (PythonHost.dll)\n\n" + stdout)
    shoot(frame, "lab7_bridge.png")
    frame.Close()


def shoot_lab8() -> None:
    """Components window: the component list, a log of real runs, all cases (launching ones only with LAB8_LAUNCH=1)."""
    from lab8 import registry
    from lab8.gui import Lab8Frame
    from ui.theme import append_log

    frame = Lab8Frame()
    frame.Show()
    log = frame.components.log
    for name, arg, dry in (("browser", None, True), ("notepad_title", "Lab 8: new title", True), ("current_dir", None, False), ("file_size", None, False), ("empty_file", None, False)):
        append_log(log, f"> {name}({arg!r}{', dry_run=True' if dry else ''})")
        try:
            append_log(log, "  " + registry.get(name).run(arg, dry_run=dry).message.replace("\n", "\n  "))
        except Exception as exc:
            append_log(log, f"  error: {exc}")
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
        settle(200)
    shoot(frame, "lab8.png")
    frame.Close()


def shoot_lab9() -> None:
    """Cython window: all cases, heat tab with the Python and Cython fields; then the integral and addition tabs."""
    from lab9 import cases
    from lab9.gui import IntegratePanel, Lab9Frame

    frame = Lab9Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    frame.heat.show((200, cases.heat_runs()))
    frame.integral.show(IntegratePanel.measure(0.0, 2.0, 10**6))
    frame.addition.x.SetValue("2")
    frame.addition.y.SetValue("3")
    frame.addition.add()
    frame.addition.show_times(frame.addition.measure(2, 3))
    frame.notebook.SetSelection(2)
    shoot(frame, "lab9.png")
    frame.notebook.SetSelection(1)
    shoot(frame, "lab9_integral.png")
    frame.notebook.SetSelection(0)
    shoot(frame, "lab9_addition.png")
    frame.Close()


def shoot_lab10() -> None:
    """zope.interface window: all cases, then four sends through the registry (the unknown object is refused)."""
    from lab10.gui import Lab10Frame

    frame = Lab10Frame()
    frame.Show()
    for index in range(len(frame.cases._cases)):
        frame.cases.run_index(index)
    panel = frame.send_panel
    for choice in (3, 2, 1, 0):  # object(), email, send_text, SMS
        panel.service.SetSelection(choice)
        panel._on_service(None)
        panel.send()
    shoot(frame, "lab10.png")
    frame.Close()


def main() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    app = wx.App(False)
    app.SetAppearance(wx.App.Appearance.Light)  # dark mode hides StaticText on white panels
    wanted = set(sys.argv[1:]) or {"launcher", "lab1", "lab2"}
    if "launcher" in wanted:
        shoot_launcher()
    if wanted & {"lab1", "lab2"}:
        shoot_labs_1_2()
    if "lab3" in wanted:
        shoot_lab3()
    if "lab4" in wanted:
        shoot_lab4()
    if "lab5" in wanted:
        shoot_lab5()
    if "lab6" in wanted:
        shoot_lab6()
    if "lab7" in wanted:
        shoot_lab7()
    if "lab8" in wanted:
        shoot_lab8()
    if "lab9" in wanted:
        shoot_lab9()
    if "lab10" in wanted:
        shoot_lab10()


if __name__ == "__main__":
    main()
    sys.exit(0)
