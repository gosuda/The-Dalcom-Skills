"""Test real CLI imports, including failures that compile successfully."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = Path("scripts/check-python-floor.py")


class StartupChecks(unittest.TestCase):
    def test_current_interpreter(self) -> None:
        subprocess.run([sys.executable, "-B", str(ROOT / GATE)], timeout=135, check=True)

    def test_initialization_error_names_script(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "plugins/dstack-core/skills/ci-fix/scripts/inspect_example.py"
            target.parent.mkdir(parents=True)
            target.write_text("raise TypeError('module initialization')\n", encoding="utf-8")
            (root / "scripts").mkdir()
            shutil.copyfile(ROOT / GATE, root / GATE)
            result = subprocess.run(
                [sys.executable, "-B", str(root / GATE)], cwd=root,
                capture_output=True, text=True, timeout=40,
            )
            self.assertEqual(result.returncode, 1, result)
            self.assertIn("inspect_example.py", result.stderr)
            self.assertIn("module initialization", result.stderr)
