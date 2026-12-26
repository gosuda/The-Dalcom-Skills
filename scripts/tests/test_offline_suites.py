"""Offline accounting: executed, skipped, failed, and timed-out checks stay distinct.

Property under attack: for any mix of child outcomes, the offline summary counts
only executed checks (passed, failed, timed out) and reports skips separately,
configured suites execute once across renames or reorderings and propagate child
failures, and a hung child is a timeout error, never a skip. Seam:
`check-skill-scripts.py` child runners through isolated fixture scripts, no
external service.
Oracle: hand-derived statuses, side-effect execution counts, and exit codes from
each fixture's behaviour.
Fault detected: omitting or duplicating a configured suite, swallowing a child
failure, counting the configured list length as executed, or downgrading a
timeout to a skip.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from collections import Counter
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
        self.directory = Path(tmp.name)
        self.pass_script = self._write(self.directory, "pass.py", PASS_BODY)
        self.fail_script = self._write(self.directory, "fail.py", FAIL_BODY)
        self.skip_script = self._write(self.directory, "skip.py", SKIP_BODY)
        self.hang_script = self._write(self.directory, "hang.py", HANG_BODY)

    @staticmethod
    def _write(directory: Path, name: str, body: str) -> Path:
        path = directory / name
        path.write_text(body)
        return path

    def _trace_script(self, name: str, trace_path: Path, token: str, exit_code: int = 0) -> Path:
        body = (
            "from pathlib import Path\n"
            "import sys\n"
            f"with Path({str(trace_path)!r}).open('a', encoding='utf-8') as handle:\n"
            f"    handle.write({token!r} + '\\n')\n"
            f"sys.exit({exit_code})\n"
        )
        return self._write(self.directory, name, body)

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

    def test_configured_suites_execute_once_across_renames_and_reordering(self) -> None:
        trace = self.directory / "trace.log"
        tokens = ("alpha", "beta", "gamma")
        scripts = [
            self._trace_script(f"suite_{index}.py", trace, token)
            for index, token in enumerate(tokens)
        ]
        baseline = [self._suite(f"suite-{index}", script) for index, script in enumerate(scripts)]
        reordered = [baseline[2], baseline[0], baseline[1]]
        renamed = [
            ("renamed-first", (sys.executable, str(scripts[0]))),
            ("renamed-second", (sys.executable, str(scripts[1])), None),
            ("renamed-third", (sys.executable, str(scripts[2])), 9),
        ]
        expected = {token: 1 for token in tokens}
        for candidate in (baseline, reordered, renamed):
            trace.write_text("", encoding="utf-8")
            rc, _output = self._capture(candidate)
            self.assertEqual(rc, 0)
            self.assertEqual(Counter(trace.read_text(encoding="utf-8").splitlines()), expected)

    def test_child_failures_and_unstartable_commands_propagate_from_any_position(self) -> None:
        trace = self.directory / "failure-trace.log"
        tokens = ("alpha", "beta", "gamma")
        expected = {token: 1 for token in tokens}
        for failing_index in range(len(tokens)):
            trace.write_text("", encoding="utf-8")
            suites = [
                self._suite(
                    f"pos-{index}",
                    self._trace_script(
                        f"fail_{failing_index}_{index}.py",
                        trace,
                        token,
                        exit_code=(failing_index + 3 if index == failing_index else 0),
                    ),
                )
                for index, token in enumerate(tokens)
            ]
            rc, output = self._capture(suites)
            self.assertEqual(rc, 1)
            self.assertIn(f"pos-{failing_index}: failed", output)
            self.assertEqual(Counter(trace.read_text(encoding="utf-8").splitlines()), expected)

        trace.write_text("", encoding="utf-8")
        sibling = self._trace_script("sibling.py", trace, "sibling-ran")
        unstartable_suites = [
            ("missing", ("/nonexistent/offline-verifier-xyz",), None),
            self._suite("sibling", sibling),
        ]
        rc, output = self._capture(unstartable_suites)
        self.assertEqual(rc, 1)
        self.assertIn("missing: failed: failed to start", output)
        self.assertEqual(trace.read_text(encoding="utf-8").splitlines(), ["sibling-ran"])


if __name__ == "__main__":
    unittest.main()
