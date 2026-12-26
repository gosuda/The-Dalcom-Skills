"""Offline accounting: executed, skipped, failed, and timed-out checks stay distinct.

Property under attack: for any mix of child outcomes, the offline summary counts
only executed checks (passed, failed, timed out) and reports skips separately, and
a hung child is a timeout error, never a skip. Seam: `check-skill-scripts.py`
child runners through isolated fixture scripts, no external service.
Oracle: hand-derived statuses and counts from each fixture's exit behaviour.
Fault detected: counting the configured list length as executed, or downgrading
a timeout to a skip, would make a skipped or hung suite look executed or passed.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


def _load_gate():
    spec = importlib.util.spec_from_file_location("check_skill_scripts", SCRIPTS / "check-skill-scripts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = _load_gate()

PASS_BODY = "print('ok')\n"
FAIL_BODY = "import sys\nprint('boom')\nsys.exit(1)\n"
SKIP_BODY = "import sys\nprint('SKIP: optional dependency missing')\nsys.exit(2)\n"
HANG_BODY = "import time\ntime.sleep(30)\n"


class OfflineAccountingTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        directory = Path(tmp.name)
        self.pass_script = self._write(directory, "pass.py", PASS_BODY)
        self.fail_script = self._write(directory, "fail.py", FAIL_BODY)
        self.skip_script = self._write(directory, "skip.py", SKIP_BODY)
        self.hang_script = self._write(directory, "hang.py", HANG_BODY)

    @staticmethod
    def _write(directory: Path, name: str, body: str) -> Path:
        path = directory / name
        path.write_text(body)
        return path

    @staticmethod
    def _suite(name: str, path: Path, skip_rc=None):
        return (name, (sys.executable, str(path)), skip_rc)

    def _capture(self, suites, timeout=1):
        output = StringIO()
        with redirect_stdout(output):
            rc = gate.run_offline_verify(suites, timeout=timeout)
        return rc, output.getvalue()

    def test_summary_counts_only_executed_and_separates_skip_fail_and_timeout(self) -> None:
        suites = [
            self._suite("passing-suite", self.pass_script),
            self._suite("skipping-suite", self.skip_script, skip_rc=2),
            self._suite("failing-suite", self.fail_script),
            self._suite("hanging-suite", self.hang_script),
        ]
        results = gate.offline_suite_results(suites, timeout=1)
        self.assertEqual(
            [status for _name, status, _detail in results],
            ["passed", "skipped", "failed", "timeout"],
        )
        rc, output = self._capture(suites)
        self.assertEqual(rc, 1)
        self.assertIn("failing-suite: failed", output)
        self.assertIn("hanging-suite: timeout", output)
        self.assertIn(
            "offline verification: 3 executed of 4 (1 passed, 1 skipped, 1 failed, 1 timed out)",
            output,
        )

    def test_all_executed_passing_suites_pass_despite_a_skip(self) -> None:
        suites = [
            self._suite("passing-suite", self.pass_script),
            self._suite("skipping-suite", self.skip_script, skip_rc=2),
        ]
        rc, output = self._capture(suites)
        self.assertEqual(rc, 0)
        self.assertIn(
            "offline verification: 1 executed of 2 (1 passed, 1 skipped, 0 failed, 0 timed out)",
            output,
        )

    def test_offline_verify_fails_when_no_check_executes(self) -> None:
        suites = [
            self._suite("skipping-suite", self.skip_script, skip_rc=2),
        ]
        rc, output = self._capture(suites)
        self.assertEqual(rc, 1)
        self.assertIn(
            "offline verification: 0 executed of 1 (0 passed, 1 skipped, 0 failed, 0 timed out)",
            output,
        )
        rc, output = self._capture([])
        self.assertEqual(rc, 1)
        self.assertIn("offline verification: 0 executed of 0", output)

    def test_self_check_timeout_is_an_error_never_a_skip(self) -> None:
        checks = [(str(self.pass_script), 2), (str(self.hang_script), 2)]
        results = gate._self_check_results(checks, timeout=1)
        self.assertEqual(
            [status for _name, status, _detail in results],
            ["passed", "timeout"],
        )
        output = StringIO()
        with redirect_stdout(output):
            errors = gate.self_check_errors(checks, timeout=1)
        self.assertEqual(len(errors), 1)
        self.assertIn("timed out", errors[0])

    def test_startup_timeout_is_reported_as_an_error(self) -> None:
        errors = gate.startup_errors([self.hang_script], timeout=1)
        self.assertEqual(len(errors), 1)
        self.assertIn("timed out", errors[0])
        self.assertEqual(gate.startup_errors([self.pass_script]), [])

    def test_named_offline_suites_are_the_three_self_tests(self) -> None:
        names = [name for name, _argv, _skip_rc in gate.OFFLINE_SUITES]
        self.assertEqual(
            names,
            ["manifest-policy", "mcp-handshake-self-test", "compound-validator-self-test"],
        )
        suffixes = ["render-skill-manifests.mjs", "check-mcp-handshake.mjs", "validate-record.py"]
        for (_name, argv, _skip_rc), suffix in zip(gate.OFFLINE_SUITES, suffixes):
            self.assertEqual(argv[-1], "--self-test")
            self.assertTrue(argv[1].endswith(suffix), argv)
        results = gate.offline_suite_results([("missing", ("/nonexistent/offline-verifier-xyz",), None)])
        self.assertEqual(results[0][1], "failed")
        self.assertIn("failed to start", results[0][2])


if __name__ == "__main__":
    unittest.main()
