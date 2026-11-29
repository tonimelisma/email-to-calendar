#!/usr/bin/env python3
"""Tests for utils/calendar_ops.py and its wrappers, against a stand-in gog."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from gog_sandbox import GogSandbox, SCRIPTS_DIR, UTILS_DIR

# Each would run a command (creating a file named "pwned") if it ever reached a shell.
HOSTILE_TITLE = 'Lunch with "Bob" & Ann\'s team $(touch pwned) `touch pwned`'
HOSTILE_CALENDAR = "team calendar $(touch pwned); echo 'x'"
HOSTILE_DESCRIPTION = "Bring  two   spaces, 'single' and \"double\" quotes, $(touch pwned)"
ATTRIBUTION = "\n\n---\nCreated by Ripurapu (AI assistant)"


class GogSandboxTestCase(unittest.TestCase):
    send_updates = False

    def setUp(self):
        self.sandbox = GogSandbox(send_updates=self.send_updates)

    def tearDown(self):
        self.sandbox.cleanup()

    def assert_no_shell(self):
        self.assertFalse(os.path.exists(os.path.join(self.sandbox.root, "pwned")),
                         "an argument was evaluated by a shell")


# Validates: E2C-070
class TestCalendarOpsArgumentsArriveUnchanged(GogSandboxTestCase):

    def test_create_passes_each_argument_unchanged(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "create",
            "--summary", HOSTILE_TITLE,
            "--from", "2026-03-05T10:00:00", "--to", "2026-03-05T11:30:00",
            "--calendar-id", HOSTILE_CALENDAR,
            "--description", HOSTILE_DESCRIPTION)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "calendar", "create", HOSTILE_CALENDAR,
            "--summary", HOSTILE_TITLE,
            "--from", "2026-03-05T10:00:00", "--to", "2026-03-05T11:30:00",
            "--json", "--description", HOSTILE_DESCRIPTION,
        ]])
        self.assert_no_shell()

    def test_update_passes_each_argument_unchanged(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "update",
            "--event-id", "evt 'quoted' $(touch pwned)",
            "--summary", HOSTILE_TITLE,
            "--calendar-id", HOSTILE_CALENDAR)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "calendar", "update", HOSTILE_CALENDAR, "evt 'quoted' $(touch pwned)",
            "--summary", HOSTILE_TITLE, "--json",
        ]])
        self.assert_no_shell()

    def test_delete_passes_each_argument_unchanged(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "delete",
            "--event-id", "evt \"1\" $(touch pwned)", "--calendar-id", HOSTILE_CALENDAR)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "calendar", "delete", HOSTILE_CALENDAR, "evt \"1\" $(touch pwned)",
        ]])
        self.assert_no_shell()


# Validates: E2C-070
class TestCalendarWrappersArgumentsArriveUnchanged(GogSandboxTestCase):

    def test_create_event_sh_passes_each_argument_unchanged(self):
        result = self.sandbox.script(
            "create_event.sh", HOSTILE_CALENDAR, HOSTILE_TITLE, "2026-03-05",
            "10:00", "11:30", HOSTILE_DESCRIPTION, "")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "calendar", "create", HOSTILE_CALENDAR,
            "--summary", HOSTILE_TITLE,
            "--from", "2026-03-05T10:00:00", "--to", "2026-03-05T11:30:00",
            "--json", "--description", HOSTILE_DESCRIPTION + ATTRIBUTION,
        ]])
        self.assertIn("Event ID: evt-stand-in-1", result.stderr)
        self.assert_no_shell()

    def test_calendar_search_sh_passes_each_argument_unchanged(self):
        result = self.sandbox.script(
            "calendar_search.sh", "--calendar-id", HOSTILE_CALENDAR,
            "--from", "2026-03-05T00:00:00", "--to", "2026-03-06T00:00:00")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "calendar", "events", HOSTILE_CALENDAR, "--json",
            "--from", "2026-03-05T00:00:00", "--to", "2026-03-06T00:00:00",
        ]])
        self.assert_no_shell()


# Validates: E2C-070
class TestNoCommandIsBuiltFromAString(unittest.TestCase):
    """The provider layer never hands a command line to a shell."""

    def test_wrappers_never_eval(self):
        for name in sorted(os.listdir(SCRIPTS_DIR)):
            if not name.endswith(".sh"):
                continue
            with open(os.path.join(SCRIPTS_DIR, name), encoding="utf-8") as script:
                for number, line in enumerate(script, 1):
                    code = line.split("#", 1)[0] if line.lstrip().startswith("#") else line
                    self.assertIsNone(re.search(r"(^|[;&|(]\s*)eval\b", code.strip()),
                                      f"{name}:{number} uses eval")

    def test_utilities_never_use_a_shell(self):
        for name in sorted(os.listdir(UTILS_DIR)):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(UTILS_DIR, name), encoding="utf-8") as module:
                source = module.read()
            for pattern in (r"shell\s*=\s*True", r"os\.system\(", r"os\.popen\("):
                self.assertIsNone(re.search(pattern, source), f"{name} matches {pattern}")


# Validates: E2C-071
class TestSendUpdatesWhenSupported(GogSandboxTestCase):
    send_updates = True

    def test_create_with_attendees_sends_updates(self):
        result = self.sandbox.script(
            "create_event.sh", "primary", "Planning", "2026-03-05", "10:00", "11:30",
            "", "guest@example.com")

        self.assertEqual(result.returncode, 0, result.stderr)
        [create] = self.sandbox.calls()
        self.assertEqual(create[:3], ["calendar", "create", "primary"])
        self.assertEqual(create[create.index("--attendees") + 1], "guest@example.com")
        self.assertEqual(create[create.index("--send-updates") + 1], "all")
        self.assertIn(["calendar", "create", "--help"], self.sandbox.calls(help_calls=True))

    def test_update_with_attendees_sends_updates(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "update", "--event-id", "evt-1",
            "--add-attendees", "guest@example.com", "--calendar-id", "primary")

        self.assertEqual(result.returncode, 0, result.stderr)
        [update] = self.sandbox.calls()
        self.assertEqual(update[:4], ["calendar", "update", "primary", "evt-1"])
        self.assertEqual(update[update.index("--send-updates") + 1], "all")

    def test_without_attendees_no_updates_are_sent(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "create", "--summary", "Solo",
            "--from", "2026-03-05T10:00:00", "--to", "2026-03-05T11:00:00")

        self.assertEqual(result.returncode, 0, result.stderr)
        [create] = self.sandbox.calls()
        self.assertNotIn("--send-updates", create)


# Validates: E2C-071
class TestNoSendUpdatesWhenUnsupported(GogSandboxTestCase):
    send_updates = False

    def test_create_with_attendees_omits_send_updates(self):
        result = self.sandbox.script(
            "create_event.sh", "primary", "Planning", "2026-03-05", "10:00", "11:30",
            "", "guest@example.com")

        self.assertEqual(result.returncode, 0, result.stderr)
        [create] = self.sandbox.calls()
        self.assertIn("--attendees", create)
        self.assertNotIn("--send-updates", create)

    def test_update_with_attendees_omits_send_updates(self):
        result = self.sandbox.utility(
            "calendar_ops.py", "update", "--event-id", "evt-1",
            "--add-attendees", "guest@example.com", "--calendar-id", "primary")

        self.assertEqual(result.returncode, 0, result.stderr)
        [update] = self.sandbox.calls()
        self.assertIn("--add-attendee", update)
        self.assertNotIn("--send-updates", update)


if __name__ == "__main__":
    unittest.main()
