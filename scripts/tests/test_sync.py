"""Exercise both sync CLIs without reading a user's instruction files."""
from __future__ import annotations

import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
BASE = (SCRIPTS.parent / "system-prompt-baseline.md").read_bytes()
OVERLAY = b"<role>\nlocal\n</role>\n"
PERSONA = OVERLAY.replace(b"\n", b"\r\n") + b"\n"


class SyncTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.styles = self.root / "plugins/dstack-core/output-styles"
        self.styles.mkdir(parents=True)
        (self.root / "system-prompt-baseline.md").write_bytes(BASE)
        (self.root / "scripts").mkdir()
        shutil.copyfile(SCRIPTS / "sync-baseline.py", self.root / "scripts/sync-baseline.py")
        self.one = self.root / "codex"
        self.two = self.root / "omp"
        self.args = ["--carrier", f"codex={self.one}", "--carrier", f"omp={self.two}"]

    def cli(self, tool: str, *args: str) -> subprocess.CompletedProcess[str]:
        script = (self.root / "scripts" if tool == "baseline" else SCRIPTS) / f"sync-{tool}.py"
        result = subprocess.run(
            [sys.executable, "-B", str(script), *args], cwd=self.root,
            text=True, capture_output=True, timeout=15,
        )
        self.assertNotIn("Traceback", result.stderr)
        return result

    def test_failed_audit_preserves_target_and_repairs_other_carrier(self) -> None:
        custom = OVERLAY + BASE.replace(b"<code_tools>\n", b"<code_tools>\nlocal tool\n")
        drift = custom.replace(b"<working_guards>\n", b"<working_guards>\nold\n")
        self.assertNotEqual(custom, drift)
        for bad in (drift + b"\n<unmapped>\nx\n</unmapped>\n",
                    drift.replace(b"code_tools>", b"absent>"),
                    drift + b"\n<working_guards>\nx\n</working_guards>\n"):
            with self.subTest(end=bad[-40:]):
                self.one.write_bytes(bad)
                self.two.write_bytes(drift)
                self.two.chmod(0o640)
                preview = self.cli("carriers", "--check", *self.args)
                self.assertEqual(preview.returncode, 1)
                self.assertIn(f"{self.one}: would rewrite <working_guards>", preview.stdout)
                self.assertIn(str(self.one), preview.stderr)
                self.assertEqual(self.one.read_bytes(), bad)
                self.assertEqual(self.two.read_bytes(), drift)
                result = self.cli("carriers", *self.args)
                self.assertEqual(result.returncode, 1)
                self.assertIn(str(self.one), result.stderr)
                self.assertNotIn(f"{self.one}: rewrote", result.stdout)
                self.assertEqual(self.one.read_bytes(), bad)
                self.assertEqual(self.two.read_bytes(), custom)
                if os.name == "posix":
                    self.assertEqual(self.two.stat().st_mode & 0o777, 0o640)
                self.one.unlink()
                before = self.two.stat().st_mtime_ns
                self.assertEqual(self.cli("carriers", *self.args).returncode, 0)
                self.assertEqual(before, self.two.stat().st_mtime_ns)

    def test_failed_replace_cleans_up(self) -> None:
        drift = BASE.replace(b"<working_guards>\n", b"<working_guards>\nold\n")
        self.one.write_bytes(drift)
        script = str(SCRIPTS / "sync-carriers.py")
        stderr = StringIO()
        with patch.object(sys, "argv", [script, *self.args]), patch.object(sys, "path", sys.path.copy()), \
                patch("os.replace", side_effect=OSError("replace failed")), \
                redirect_stdout(StringIO()), redirect_stderr(stderr):
            self.assertEqual(runpy.run_path(script)["main"](), 1)
        self.assertIn("replace failed", stderr.getvalue())
        self.assertEqual(self.one.read_bytes(), drift)
        self.assertFalse(list(self.root.glob(".codex.tmp.*")))

    def test_tail_bytes_and_relative_paths(self) -> None:
        style = self.styles / "a.md"
        style.write_bytes(PERSONA + BASE.replace(b"\n", b"\r\n"))
        rel = str(style.relative_to(self.root))
        absolute = self.cli("baseline", "--check", str(style))
        self.assertEqual(absolute.returncode, 1)
        relative = self.cli("baseline", "--check", rel)
        self.assertEqual(relative.returncode, 1)
        self.assertEqual(absolute.stderr, relative.stderr)
        self.assertEqual(self.cli("baseline", rel).returncode, 1)
        self.assertEqual(style.read_bytes(), PERSONA + BASE)
        self.assertEqual(self.cli("baseline", "--check").returncode, 0)

    def test_preflight_all_styles(self) -> None:
        first = self.styles / "a.md"
        first.write_bytes(PERSONA + BASE + b"old")
        (self.styles / "b.md").write_bytes(PERSONA)
        self.assertEqual(self.cli("baseline", "unrelated.md").returncode, 0)
        self.assertEqual(self.cli("baseline").returncode, 2)
        self.assertEqual(first.read_bytes(), PERSONA + BASE + b"old")
