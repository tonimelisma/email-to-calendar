#!/usr/bin/env python3
"""Tests for utils/email_ops.py and its wrappers, against a stand-in gog."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from gog_sandbox import GogSandbox

# Would run a command (creating a file named "pwned") if it ever reached a shell.
HOSTILE_ID = "msg \"1\" 'two' $(touch pwned) `touch pwned`"


# Validates: E2C-070
class TestEmailArgumentsArriveUnchanged(unittest.TestCase):

    def setUp(self):
        self.sandbox = GogSandbox(send_updates=False)

    def tearDown(self):
        self.sandbox.cleanup()

    def assert_no_shell(self):
        self.assertFalse(os.path.exists(os.path.join(self.sandbox.root, "pwned")),
                         "an argument was evaluated by a shell")

    def test_email_modify_sh_passes_each_argument_unchanged(self):
        result = self.sandbox.script(
            "email_modify.sh", "--email-id", HOSTILE_ID,
            "--remove-labels", "UNREAD,INBOX", "--add-labels", "My Label $(touch pwned)")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "gmail", "modify", HOSTILE_ID,
            "--remove-labels", "UNREAD,INBOX", "--add-labels", "My Label $(touch pwned)",
        ]])
        self.assert_no_shell()

    def test_read_passes_each_argument_unchanged(self):
        result = self.sandbox.utility("email_ops.py", "read", "--email-id", HOSTILE_ID)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [["gmail", "get", HOSTILE_ID]])
        self.assert_no_shell()

    def test_search_passes_each_argument_unchanged(self):
        query = "from:\"A B\" subject:'x y' $(touch pwned)"
        result = self.sandbox.utility("email_ops.py", "search", "--query", query, "--max", "5")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [["gmail", "messages", "search", query, "--max", "5"]])
        self.assert_no_shell()

    def test_send_passes_each_argument_unchanged(self):
        subject = "Reminder: \"RSVP\" by Friday $(touch pwned)"
        body = "Line one\nLine 'two' with  spaces `touch pwned`"
        result = self.sandbox.utility(
            "email_ops.py", "send", "--to", "guest@example.com",
            "--subject", subject, "--body", body)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.sandbox.calls(), [[
            "gmail", "send", "--to", "guest@example.com", "--subject", subject, "--body", body,
        ]])
        self.assert_no_shell()


if __name__ == "__main__":
    unittest.main()
