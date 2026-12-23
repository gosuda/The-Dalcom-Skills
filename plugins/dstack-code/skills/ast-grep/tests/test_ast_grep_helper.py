#!/usr/bin/env python3
"""Regression tests for scripts/ast_grep_helper.py using a local ast-grep stub.

Stdlib only. Never touches files outside TemporaryDirectory.
"""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parent.parent / "scripts" / "ast_grep_helper.py"

STUB_SCRIPT = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json
    import os
    import sys

    args = sys.argv[1:]
    log_path = os.environ["AST_GREP_STUB_LOG"]
    config = json.loads(os.environ["AST_GREP_STUB_CONFIG"])

    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")

    if "--debug-query=pattern" in args:
        spec = config["debug"]
    elif "--update-all" in args:
        spec = config["apply"]
    elif "--json=compact" in args:
        spec = config["preview"]
    else:
        spec = {"rc": 99, "stdout": "", "stderr": "unexpected stub invocation\\n"}

    if spec.get("stdout"):
        sys.stdout.write(spec["stdout"])
    if spec.get("stderr"):
        sys.stderr.write(spec["stderr"])
    sys.exit(spec["rc"])
    """
)


class AstGrepHelperTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.stub = self.bin_dir / "ast-grep"
        self.stub.write_text(STUB_SCRIPT, encoding="utf-8")
        self.stub.chmod(self.stub.stat().st_mode | stat.S_IXUSR)

        self.log_file = self.root / "calls.jsonl"
        self.sample_file = self.root / "sample.py"
        self.original_content = "f(a)\n"
        self.sample_file.write_text(self.original_content, encoding="utf-8")

        self.sample_match = [
            {
                "file": str(self.sample_file),
                "lines": "f(a)",
                "replacement": "g(a)",
                "range": {"start": {"line": 0, "column": 0}},
            }
        ]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_helper(
        self,
        args: list[str],
        *,
        debug: dict | None = None,
        preview: dict | None = None,
        apply: dict | None = None,
    ) -> subprocess.CompletedProcess[str]:
        config = {
            "debug": debug or {"rc": 0, "stdout": "", "stderr": "call (identifier)\n"},
            "preview": preview or {"rc": 1, "stdout": "", "stderr": ""},
            "apply": apply or {"rc": 0, "stdout": "", "stderr": ""},
        }
        env = os.environ.copy()
        env["PATH"] = f"{self.bin_dir}{os.pathsep}{env.get('PATH', '')}"
        env["AST_GREP_STUB_LOG"] = str(self.log_file)
        env["AST_GREP_STUB_CONFIG"] = json.dumps(config)
        return subprocess.run(
            [sys.executable, str(HELPER), *args],
            capture_output=True,
            text=True,
            env=env,
        )

    def read_calls(self) -> list[list[str]]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)
            for line in self.log_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def assert_single_json_stdout(self, stdout: str) -> object:
        decoder = json.JSONDecoder()
        stripped = stdout.strip()
        self.assertTrue(stripped, "expected non-empty JSON on stdout")
        value, end = decoder.raw_decode(stripped)
        self.assertEqual(
            end,
            len(stripped),
            f"expected exactly one JSON value on stdout, got trailing text: {stripped[end:]!r}",
        )
        return value

    def test_validate_debug_query_nonzero_exit_fails(self) -> None:
        proc = self.run_helper(
            ["validate", "f(a)", "-l", "py"],
            debug={"rc": 70, "stdout": "", "stderr": "engine unavailable\n"},
        )
        self.assertEqual(proc.returncode, 70)
        self.assertNotIn("VALID", proc.stdout)
        self.assertIn("engine unavailable", proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 1)
        self.assertIn("--debug-query=pattern", calls[0])

    def test_validate_clean_pattern_reports_valid(self) -> None:
        proc = self.run_helper(
            ["validate", "f(a)", "-l", "py"],
            debug={"rc": 0, "stdout": "", "stderr": "call (identifier)\n"},
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("VALID", proc.stdout)

    def test_validate_malformed_pattern_exits_2_with_tree(self) -> None:
        proc = self.run_helper(
            ["validate", "def FN(", "-l", "py"],
            debug={"rc": 0, "stdout": "", "stderr": "ERROR (identifier)\n"},
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("MALFORMED", proc.stderr)
        self.assertIn("ERROR (identifier)", proc.stderr)

    def test_replace_validation_failure_blocks_preview_and_apply(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            debug={"rc": 70, "stdout": "", "stderr": "engine unavailable\n"},
            preview={"rc": 0, "stdout": json.dumps(self.sample_match), "stderr": ""},
        )
        self.assertEqual(proc.returncode, 70)
        self.assertEqual(proc.stdout, "")
        self.assertIn("engine unavailable", proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 1)
        self.assertIn("--debug-query=pattern", calls[0])
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_preview_nonzero_empty_stdout_fails(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--json-out"],
            preview={"rc": 70, "stdout": "", "stderr": "engine unavailable\n"},
        )
        self.assertEqual(proc.returncode, 70)
        self.assertEqual(proc.stdout, "")
        self.assertIn("engine unavailable", proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertFalse(any("--update-all" in c for c in calls))

    def test_replace_preview_nonzero_with_valid_match_refuses_apply(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={
                "rc": 70,
                "stdout": json.dumps(self.sample_match),
                "stderr": "partial scan failure\n",
            },
        )
        self.assertEqual(proc.returncode, 70)
        self.assertEqual(proc.stdout, "")
        self.assertIn("partial scan failure", proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertFalse(any("--update-all" in c for c in calls))
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_preview_exit_1_with_valid_match_refuses_apply(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 1, "stdout": json.dumps(self.sample_match), "stderr": ""},
        )
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "")
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertFalse(any("--update-all" in c for c in calls))
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_preview_invalid_json_refuses_apply(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 0, "stdout": "{not valid json", "stderr": ""},
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")
        calls = self.read_calls()
        self.assertFalse(any("--update-all" in c for c in calls))
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_preview_wrong_json_shape_refuses_apply(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 0, "stdout": json.dumps({"file": "sample.py"}), "stderr": ""},
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")
        calls = self.read_calls()
        self.assertFalse(any("--update-all" in c for c in calls))
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_no_match_exit_1_empty_is_noop(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 1, "stdout": "", "stderr": ""},
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(self.assert_single_json_stdout(proc.stdout), [])
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertFalse(any("--update-all" in c for c in calls))
        self.assertEqual(self.sample_file.read_text(encoding="utf-8"), self.original_content)

    def test_replace_dry_run_json_out_emits_single_json_value(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--json-out"],
            preview={"rc": 0, "stdout": json.dumps(self.sample_match), "stderr": ""},
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(self.assert_single_json_stdout(proc.stdout), self.sample_match)
        calls = self.read_calls()
        self.assertEqual(len(calls), 2)
        self.assertFalse(any("--update-all" in c for c in calls))

    def test_replace_apply_json_out_emits_single_json_value(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 0, "stdout": json.dumps(self.sample_match), "stderr": ""},
            apply={"rc": 0, "stdout": "updated 1 file\n", "stderr": ""},
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(self.assert_single_json_stdout(proc.stdout), self.sample_match)
        self.assertIn("updated 1 file", proc.stderr)
        self.assertIn("applied", proc.stderr)
        calls = self.read_calls()
        self.assertEqual(len(calls), 3)
        self.assertEqual(sum(1 for c in calls if "--update-all" in c), 1)

    def test_replace_apply_failure_returns_nonzero_and_empty_stdout(self) -> None:
        proc = self.run_helper(
            ["replace", "f(a)", "g(a)", str(self.sample_file), "--apply", "--json-out"],
            preview={"rc": 0, "stdout": json.dumps(self.sample_match), "stderr": ""},
            apply={"rc": 70, "stdout": "", "stderr": "disk full\n"},
        )
        self.assertEqual(proc.returncode, 70)
        self.assertEqual(proc.stdout, "")
        self.assertIn("disk full", proc.stderr)


if __name__ == "__main__":
    unittest.main()
