"""Lab 8 tests: components load dynamically and do their job; real applications open only with LAB8_LAUNCH=1."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from lab8 import cases, melody, registry
from lab8.components.base import Component
from lab8.system import ComponentError

LAUNCH = os.environ.get("LAB8_LAUNCH") == "1"


class RegistryTests(unittest.TestCase):
    def test_eight_components_by_importlib(self) -> None:
        found = registry.discover()
        self.assertEqual(
            list(found),
            ["excel", "browser", "media_player", "file_size", "notepad_hello", "empty_file", "current_dir", "notepad_title"],
        )
        for name, component in found.items():
            self.assertIsInstance(component, Component)
            self.assertEqual(type(component).__module__, f"lab8.components.{name}")

    def test_unknown_component(self) -> None:
        with self.assertRaises(ComponentError):
            registry.get("calculator")


class PlainComponentTests(unittest.TestCase):
    def test_file_size(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False) as handle:
            handle.write(b"x" * 1234)
        try:
            result = registry.get("file_size").run(handle.name)
            self.assertEqual(result.data["bytes"], 1234)
            self.assertIn("1234 bytes", result.message)
        finally:
            os.unlink(handle.name)

    def test_file_size_missing(self) -> None:
        with self.assertRaises(ComponentError):
            registry.get("file_size").run("/no/such/file")

    def test_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "a.txt"
            registry.get("empty_file").run(str(target))
            self.assertEqual(target.stat().st_size, 0)
            target.write_text("keep")
            with self.assertRaises(ComponentError):
                registry.get("empty_file").run(str(target))
            self.assertEqual(target.read_text(), "keep")

    def test_current_dir(self) -> None:
        self.assertEqual(registry.get("current_dir").run().message, os.getcwd())

    def test_melody(self) -> None:
        info = melody.describe(melody.ensure_melody())
        self.assertEqual((info["channels"], info["sample_width"]), (1, 2))
        self.assertGreater(info["seconds"], 3)


class DryRunTests(unittest.TestCase):
    def test_launchers_start_nothing(self) -> None:
        for name in cases.LAUNCHERS:
            for system in ("Darwin", "Windows", "Linux"):
                result = registry.get(name).run(dry_run=True, system=system)
                self.assertTrue(result.dry_run)
                self.assertTrue(result.command.strip(), (name, system))
                self.assertEqual(result.data, {})

    def test_windows_commands(self) -> None:
        run = lambda name, **kw: registry.get(name).run(dry_run=True, system="Windows", **kw).command  # noqa: E731
        self.assertIn('Dispatch("Excel.Application")', run("excel"))
        self.assertIn("wmplayer.exe /play", run("media_player"))
        self.assertIn('FindWindowExW(hwnd, None, "Edit", None)', run("notepad_hello"))
        self.assertIn("SetWindowTextW", run("notepad_title"))

    def test_mac_commands(self) -> None:
        run = lambda name: registry.get(name).run("x", dry_run=True, system="Darwin").command  # noqa: E731
        self.assertIn('application "Microsoft Excel"', run("excel"))
        self.assertIn('application "QuickTime Player"', run("media_player"))
        self.assertIn('application "TextEdit"', run("notepad_hello"))
        self.assertIn("set name of w", run("notepad_title"))


class CaseTests(unittest.TestCase):
    def test_non_intrusive_cases(self) -> None:
        for case in (
            cases.components_discovered, cases.melody_wav, cases.current_dir, cases.file_size,
            cases.empty_file, cases.dry_runs, cases.windows_branch, cases.linux_branch,
        ):
            with self.subTest(case.__name__):
                self.assertTrue(case())

    def test_launch_cases_are_skipped_without_the_flag(self) -> None:
        if LAUNCH:
            self.skipTest("LAB8_LAUNCH=1")
        for case in (cases.launch_excel, cases.launch_browser, cases.launch_media_player, cases.launch_notepad_title):
            self.assertEqual(case(), cases.SKIP)


@unittest.skipUnless(LAUNCH, "set LAB8_LAUNCH=1 to open Excel, Safari, QuickTime Player and TextEdit")
class LaunchTests(unittest.TestCase):
    def test_launch_cases(self) -> None:
        for case in (
            cases.launch_excel, cases.launch_browser, cases.launch_media_player,
            cases.launch_notepad_hello, cases.launch_notepad_title,
        ):
            with self.subTest(case.__name__):
                self.assertNotEqual(case(), cases.SKIP)


if __name__ == "__main__":
    unittest.main()
