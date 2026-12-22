"""Check the documented Hermes selection with a local agent stub."""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class HermesInstaller(unittest.TestCase):
    def test_supported_and_mixed_selections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            agent = home / "hermes"
            calls = home / "calls"
            agent.write_text('#!/bin/sh\necho "$*" >> "$HOME/calls"\n', encoding="utf-8")
            agent.chmod(0o755)
            env = {
                "HOME": tmp, "PATH": f"{tmp}{os.pathsep}{os.defpath}", "DSTACK_AGENTS": "hermes",
            }
            command = "plugins install gosuda/The-Dalcom-Skills/plugins/dstack-core --enable --force"
            for plugins, expected, success in [
                ("dstack-core", [command], True),
                ("dstack-native", [], False),
                ("dstack-native dstack-core", [command], False),
            ]:
                with self.subTest(plugins=plugins):
                    calls.write_text("", encoding="utf-8")
                    result = subprocess.run(
                        ["bash", str(ROOT / "install.sh")], cwd=home,
                        env={**env, "DSTACK_PLUGINS": plugins},
                        capture_output=True, text=True, timeout=15,
                    )
                    self.assertEqual(result.returncode == 0, success, result)
                    self.assertEqual(calls.read_text(encoding="utf-8").splitlines(), expected)
                    if not success:
                        self.assertIn("dstack-native", result.stderr)
                        self.assertIn("gh skill install", result.stderr)
                        self.assertNotIn("Installed ", result.stdout)
