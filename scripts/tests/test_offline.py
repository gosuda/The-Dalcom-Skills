"""Exercise the gate with isolated subprocesses and no live peer."""

from __future__ import annotations

import io
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = "scripts/check-skill-scripts.py"
CPU = "plugins/dstack-performance/skills/cpu-kernel-authoring/scripts/benchmark_cpu.py"
SUITES = (
    "scripts/render-skill-manifests.mjs",
    "scripts/check-mcp-handshake.mjs",
    "plugins/dstack-core/skills/compound/scripts/validate-record.py",
)


class OfflineChecks(unittest.TestCase):
    def setUp(self) -> None:
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        (self.root / "scripts").mkdir()
        shutil.copyfile(ROOT / GATE, self.root / GATE)

    def gate(self, mode: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, GATE, mode],
            cwd=self.root, text=True, capture_output=True, timeout=60, check=False,
        )

    def test_each_offline_failure_is_reported_once(self) -> None:
        for failing in SUITES:
            with self.subTest(failing=failing):
                for path in SUITES:
                    script = self.root / path
                    script.parent.mkdir(parents=True, exist_ok=True)
                    status = int(path == failing)
                    if script.suffix == ".mjs":
                        script.write_text(
                            'import { appendFileSync } from "node:fs";\n'
                            'if (process.argv.slice(2).join(" ") !== "--self-test") process.exit(3);\n'
                            f'appendFileSync("calls", "{path}\\n");\nprocess.exit({status});\n',
                            encoding="utf-8",
                        )
                    else:
                        script.write_text(
                            'import sys\nassert sys.argv[1:] == ["--self-test"]\n'
                            f'with open("calls", "a") as stream: print("{path}", file=stream)\n'
                            f'raise SystemExit({status})\n',
                            encoding="utf-8",
                        )
                calls = self.root / "calls"
                calls.write_text("", encoding="utf-8")
                result = self.gate("--offline")
                self.assertEqual(result.returncode, 1, result)
                self.assertCountEqual(calls.read_text(encoding="utf-8").splitlines(), SUITES)
                self.assertRegex(result.stdout, rf"FAIL: .*{failing}")
                self.assertIn("executed=3 passed=2 failed=1 skipped=0", result.stdout)

    def test_missing_torch_is_optional_only_in_local_checks(self) -> None:
        comparator = self.root / CPU
        comparator.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / CPU, comparator)
        comparator.with_name("torch.py").write_text("raise ModuleNotFoundError('torch')\n", encoding="utf-8")
        gate = runpy.run_path(str(self.root / GATE))
        command = gate["CPU_CHECK"]
        output = io.StringIO()
        with redirect_stdout(output):
            failed = gate["run_checks"]([command], "optional", 30, optional=command)
        self.assertEqual(failed, 0, output.getvalue())
        self.assertIn("executed=0 passed=0 failed=0 skipped=1", output.getvalue())
        strict = self.gate("--cpu")
        self.assertEqual(strict.returncode, 1, strict)
        self.assertIn("executed=1 passed=0 failed=1 skipped=0", strict.stdout)

    @unittest.skipUnless(os.name == "posix", "requires POSIX process groups")
    def test_timeout_reaches_grandchild(self) -> None:
        gate = runpy.run_path(str(self.root / GATE))
        worker = self.root / "worker.py"
        worker.write_text(
            "import signal, sys, time\n"
            "from pathlib import Path\n"
            "def stop(*args):\n"
            "    Path('stopped').touch()\n"
            "    sys.exit(0)\n"
            "signal.signal(signal.SIGTERM, stop)\n"
            "Path('started').touch()\n"
            "time.sleep(15)\n",
            encoding="utf-8",
        )
        parent = "import subprocess,sys; subprocess.run([sys.executable, 'worker.py'])"
        with redirect_stdout(io.StringIO()):
            result = gate["run_checks"]([(sys.executable, "-c", parent)], "timeout", 3)
        self.assertEqual(result, 1)
        self.assertTrue((self.root / "started").exists())
        self.assertTrue((self.root / "stopped").exists())

    def test_timeout_and_other_exit_two_are_failures(self) -> None:
        gate = runpy.run_path(str(self.root / GATE))
        for code, diagnostic in [
            ("raise SystemExit(2)", "exited 2"),
            ("import time; time.sleep(30)", "timed out"),
        ]:
            with self.subTest(code=code):
                command = (sys.executable, "-c", code)
                output = io.StringIO()
                with redirect_stdout(output):
                    failed = gate["run_checks"]([command], "optional", 1 if "sleep" in code else 30, optional=command)
                self.assertEqual(failed, 1, output.getvalue())
                self.assertIn(diagnostic, output.getvalue())
                self.assertIn("executed=1 passed=0 failed=1 skipped=0", output.getvalue())


if __name__ == "__main__":
    unittest.main()
