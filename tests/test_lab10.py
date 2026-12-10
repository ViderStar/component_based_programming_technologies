from __future__ import annotations

import io
import subprocess
import sys
import unittest
from pathlib import Path

from zope.interface.interfaces import ComponentLookupError
from zope.interface.verify import verifyClass, verifyObject

from lab10 import cases
from lab10 import lab_notifications as notifications
from lab10 import runner, users
from lab10.lab_notifications import (
    EmailNotifier,
    ILegacyMessenger,
    ILegacySMS,
    INotifier,
    LegacyMessenger,
    LegacySMS,
    LegacySMSAdapter,
)

ROOT = Path(__file__).resolve().parent.parent


class NotificationsTests(unittest.TestCase):
    def test_script_prints_the_handout_output(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "lab10.lab_notifications"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        self.assertEqual(result.stdout, cases.LAB_EXPECTED)

    def test_verify(self) -> None:
        components = notifications.build_registry()
        adapter = components.getAdapter(LegacySMS(), INotifier)
        self.assertTrue(verifyClass(ILegacySMS, LegacySMS))
        self.assertTrue(verifyClass(INotifier, LegacySMSAdapter))
        self.assertTrue(verifyObject(INotifier, adapter))
        self.assertFalse(INotifier.providedBy(LegacySMS()))

    def test_send_notification_refuses_a_foreign_object(self) -> None:
        with self.assertRaises(TypeError):
            notifications.send_notification(LegacySMS(), "+7", "x")

    def test_email_through_the_unchanged_function(self) -> None:
        printed = cases.capture(lambda: notifications.send_notification(EmailNotifier(), "student@example.com", "Привет!"))
        self.assertEqual(printed, "Email для student@example.com: Привет!\n")

    def test_second_legacy_api_in_the_same_registry(self) -> None:
        components = notifications.build_registry()
        notifier = components.getAdapter(LegacyMessenger(), INotifier)
        self.assertEqual(
            cases.capture(lambda: notifications.send_notification(notifier, "+7-900-111-22-33", "Привет!")),
            "Мессенджер +7-900-111-22-33: Привет!\n",
        )
        self.assertEqual(len(list(components.registeredAdapters())), 2)

    def test_missing_adapter(self) -> None:
        components = notifications.build_registry()
        with self.assertRaises(ComponentLookupError):
            components.getAdapter(object(), INotifier)
        self.assertIsNone(components.queryAdapter(object(), INotifier))
        self.assertIsNone(notifications.build_registry(messenger=False).queryAdapter(LegacyMessenger(), INotifier))

    def test_registries_are_independent(self) -> None:
        full, partial = notifications.build_registry(), notifications.build_registry(messenger=False)
        self.assertIsNotNone(full.queryAdapter(LegacyMessenger(), INotifier))
        self.assertIsNone(partial.queryAdapter(LegacyMessenger(), INotifier))
        self.assertTrue(full.unregisterAdapter(notifications.LegacyMessengerAdapter, (ILegacyMessenger,), INotifier))
        self.assertIsNone(full.queryAdapter(LegacyMessenger(), INotifier))


class UsersTests(unittest.TestCase):
    def test_transcript_of_the_handout(self) -> None:
        self.assertEqual(cases.capture(users.main), cases.ZOPE5_EXPECTED)

    def test_bot_is_added_without_touching_print_user(self) -> None:
        registry = users.setup_registry()
        bot = users.ExternalBot("bot-42")
        with self.assertRaises(TypeError):
            users.print_user(bot, registry)
        users.register_bot(registry)
        self.assertEqual(cases.capture(lambda: users.print_user(bot, registry)), "[Вывод профиля]: Бот bot-42\n")

    def test_registration_is_per_registry(self) -> None:
        users.register_bot(users.setup_registry())
        with self.assertRaises(TypeError):
            users.print_user(users.ExternalBot("x"), users.setup_registry())


class CasesTests(unittest.TestCase):
    def test_every_case_passes(self) -> None:
        results = runner.run_lab10()
        self.assertEqual(len(results), len(runner.CASES))
        self.assertTrue(all(results.values()))

    def test_capture_does_not_leak_to_stdout(self) -> None:
        buffer = io.StringIO()
        import contextlib

        with contextlib.redirect_stdout(buffer):
            cases.email_notifier()
        self.assertEqual(buffer.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
