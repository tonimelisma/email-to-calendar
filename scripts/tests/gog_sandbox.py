#!/usr/bin/env python3
"""A temporary HOME and PATH with the stand-in `gog` (fake_gog.py) on it."""

import json
import os
import shutil
import stat
import subprocess
import tempfile

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.dirname(TESTS_DIR)
UTILS_DIR = os.path.join(SCRIPTS_DIR, "utils")


class GogSandbox:
    """Runs the skill's scripts against the stand-in gog with a throwaway HOME."""

    def __init__(self, send_updates: bool):
        self.root = tempfile.mkdtemp()
        self.home = os.path.join(self.root, "home")
        bin_dir = os.path.join(self.root, "bin")
        os.makedirs(self.home)
        os.makedirs(bin_dir)
        gog = os.path.join(bin_dir, "gog")
        shutil.copyfile(os.path.join(TESTS_DIR, "fake_gog.py"), gog)
        os.chmod(gog, os.stat(gog).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        self.log = os.path.join(self.root, "gog_calls.jsonl")
        self.env = dict(os.environ)
        self.env.update({
            "HOME": self.home,
            "PATH": bin_dir + os.pathsep + os.environ.get("PATH", ""),
            "FAKE_GOG_LOG": self.log,
            "FAKE_GOG_SEND_UPDATES": "1" if send_updates else "0",
        })

    def run(self, *argv: str) -> subprocess.CompletedProcess:
        """Run a command in the sandbox, from its root directory."""
        return subprocess.run(list(argv), env=self.env, cwd=self.root,
                              capture_output=True, text=True, timeout=60)

    def script(self, name: str, *args: str) -> subprocess.CompletedProcess:
        """Run a wrapper script from scripts/."""
        return self.run("bash", os.path.join(SCRIPTS_DIR, name), *args)

    def utility(self, name: str, *args: str) -> subprocess.CompletedProcess:
        """Run a Python utility from scripts/utils/."""
        return self.run("python3", os.path.join(UTILS_DIR, name), *args)

    def calls(self, help_calls: bool = False) -> list:
        """Every recorded gog argv, without the `--help` probes unless asked."""
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as log:
            calls = [json.loads(line) for line in log if line.strip()]
        return [c for c in calls if help_calls or "--help" not in c]

    def cleanup(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)
