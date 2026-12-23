"""Offline CLI checks. Timer, perf and builder fixtures make no hardware claims."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "plugins/dstack-performance/skills/cpu-kernel-authoring/scripts"
OP = ("--kernel-package", "my-kernel", "--op", "my_kernel.forward")


class CpuTrials(unittest.TestCase):
    def setUp(self) -> None:
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.env = {
            **os.environ,
            "PATH": f"{self.root}{os.pathsep}{os.environ['PATH']}",
            "PYTHONPATH": str(self.root),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        self.put("torch/__init__.py", """
            from contextlib import nullcontext as no_grad
            bfloat16, float16, float32, float64 = range(4)
            class Tensor: pass
            def get_num_threads(): return 1
            def set_num_threads(n): pass
            def randn(*shape, **kwargs): return "synthetic"
        """)
        self.put("torch/utils/benchmark.py", """
            from pathlib import Path
            class Timer:
                median = 0.000005
                def __init__(self, *, stmt, globals, label, **options):
                    self.stmt, self.ns = stmt, globals
                    with Path("timers").open("a") as stream:
                        print(label, file=stream)
                def blocked_autorange(self, **options):
                    for _ in range(2): exec(self.stmt, self.ns)
                    return self
        """)
        self.put("yaml.py", "def safe_load(stream): return {}")
        self.put("nested/base.py", """
            def get_inputs(): return ([1],)
            def get_reference_output(x): return {"nested": [x]}
        """)
        self.put("my_kernel.py", "def forward(x): return {'nested': [x]}")
        self.baseline = "nested/base.py"
        self.state = self.root / "trials/demo/state.json"

    def put(self, name: str, body: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(body).lstrip())
        if body.lstrip().startswith("#!"):
            path.chmod(0o755)

    def cli(self, script: str, *args: str, ok: bool = True) -> str:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / f"{script}.py"), *args],
            env=self.env, cwd=self.root, text=True, capture_output=True, timeout=60,
        )
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, log)
        return log

    def trial(self, command: str, *args: str, ok: bool = True) -> str:
        return self.cli("trial_manager", command, "demo", *args, ok=ok)

    def test_mutation_and_exception_stop_before_timing(self) -> None:
        for body in ("x[0] += 1\n    return {'nested': [x]}", "raise ValueError('broken kernel')"):
            self.put("my_kernel.py", f"def forward(x):\n    {body}")
            for cache in ((), ("--baseline-us", "10")):
                log = self.cli("benchmark_cpu", self.baseline, *OP, *cache, ok=False)
                self.assertIn("FAILED", log)
                self.assertNotIn("Speedup", log)
                self.assertFalse((self.root / "timers").exists())

    def test_identity_and_in_place_keep_input_aliases(self) -> None:
        self.cli("benchmark_cpu", self.baseline, *OP)
        self.assertEqual((self.root / "timers").read_text().splitlines(), ["Baseline", "Kernel"])
        operation = """
            def forward(x, y):
                assert x is y and x == [1]
                x[0] += 1
                return y
        """
        self.put(self.baseline, operation + "\nget_reference_output = forward\ndef get_inputs(): return ([1],) * 2")
        self.put("my_kernel.py", operation)
        log = self.cli("benchmark_cpu", self.baseline, *OP, "--baseline-us", "100000")
        self.assertIn("Speedup", log)

    def test_package_mismatch(self) -> None:
        self.cli("benchmark_cpu", self.baseline, "--kernel-package", "absent", *OP[2:], ok=False)
        self.assertFalse((self.root / "timers").exists())

    def save_pair(self) -> None:
        self.trial("init", self.baseline)
        for index, time in enumerate(("5", "8")):
            self.put("src/my_kernel.py", f"""
                from pathlib import Path
                def forward(x):
                    Path("ran").write_text("t{index}")
                    return {{"nested": [x]}}
            """)
            self.trial("save", "src", "--strategy", f"reorder reduction in pass {index}")
            self.trial("result", f"t{index}", "--correctness", "pass", "--baseline_us", "10", "--kernel_us", time)

    def test_rank_by_timings_and_preserve_state(self) -> None:
        self.save_pair()
        before = self.state.read_bytes()
        for field, value in (("baseline_us", "nan"), ("kernel_us", "0"), ("speedup", "inf"),
                             ("speedup", "5"), ("kernel_us", "-1")):
            self.trial("result", "t1", f"--{field}", value, ok=False)
            self.assertEqual(before, self.state.read_bytes())
        self.assertIn("t0", self.trial("best"))
        self.trial("result", "t0", "--correctness", "fail")
        self.assertIn("t1", self.trial("best"))
        self.trial("result", "t1", "--kernel_us", "3", "--speedup", "3.33")
        self.assertEqual(json.loads(self.state.read_bytes())["trials"]["t1"]["speedup"], 10 / 3)
        self.trial("result", "t1", "--correctness", "fail")
        self.trial("save", "src")
        self.trial("result", "t2", "--correctness", "pass", "--speedup", "100")
        self.trial("finalize", "out/", ok=False)

    def test_corrupt_state_cannot_finalize(self) -> None:
        self.save_pair()
        before = self.state.read_bytes()
        for key, value in (("baseline_us", True), ("kernel_us", float("inf")), ("speedup", 9), ("cache", 0)):
            state = json.loads(before)
            if key == "cache":
                state["baseline_us"] = [value]
            else:
                state["trials"]["t1"][key] = value
            corrupt = json.dumps(state)
            self.state.write_text(corrupt)
            self.trial("finalize", "out/", ok=False)
            self.assertEqual(corrupt, self.state.read_text())

    def test_interrupted_write(self) -> None:
        self.save_pair()
        before = self.state.read_bytes()
        self.put("sitecustomize.py", """
            import json
            def fail(data, stream, **kwargs):
                stream.write("{")
                raise OSError("disk full")
            json.dump = fail
        """)
        log = self.trial("result", "t0", "--correctness", "fail", ok=False)
        self.assertIn("disk full", log)
        self.assertEqual(before, self.state.read_bytes())
        self.assertIn("t0", self.trial("best"))

    def test_measure_rebuilds_and_loads_only_the_winner(self) -> None:
        self.put("src/measurement.json", "obsolete")
        self.put("src/dist/stale.whl", "obsolete")
        self.save_pair()
        self.put("kernel-builder", """
            #!/usr/bin/env python3
            from pathlib import Path
            from zipfile import ZipFile
            Path("dist").mkdir()
            with ZipFile("dist/my_kernel-1-py3-none-any.whl", "w") as wheel:
                wheel.write("my_kernel.py")
        """)
        self.put("pip", """
            #!/usr/bin/env python3
            from zipfile import ZipFile
            import sys
            with ZipFile(sys.argv[2]) as wheel:
                wheel.extractall(sys.argv[sys.argv.index("--target") + 1])
        """)
        self.put("numactl", """
            #!/bin/sh
            [ "$1" = --cpunodebind=0 ] && [ "$2" = --membind=0 ] || exit 1
            shift 2
            exec "$@"
        """)
        self.put("my_kernel.py", "raise RuntimeError('stale installation')")
        report = self.root / "out/measurement.json"
        for winner in ("t0", "t1"):
            if winner == "t1":
                self.trial("result", "t0", "--correctness", "fail")
            overrides = ("--atol", "0", "--rtol", "0.0002") if winner == "t1" else ()
            self.trial("measure", "out/", *OP, *overrides)
            recorded = json.loads(report.read_bytes())
            if overrides:
                self.assertEqual(recorded["tolerance_reason"], "reorder reduction in pass 1")
                self.assertEqual(recorded["atol"], 0)
                self.assertEqual(recorded["rtol"], 0.0002)
                self.assertTrue(recorded["tolerances"])
                for tolerance in recorded["tolerances"].values():
                    self.assertEqual(tolerance, {"atol": 0, "rtol": 0.0002})
            else:
                self.assertIsNone(recorded["tolerance_reason"])
                self.assertIsNone(recorded["atol"])
                self.assertIsNone(recorded["rtol"])
            self.assertEqual((self.root / "ran").read_text(), winner)
            self.assertEqual(recorded["trial_id"], winner)
            self.assertEqual(recorded["correctness"], "pass")
            self.assertEqual(recorded["baseline_us"], 5)
            self.assertEqual(recorded["kernel_us"], 5)
            wheel = self.root / "out/dist" / recorded["wheel"]
            self.assertEqual(recorded["wheel_sha256"], hashlib.sha256(wheel.read_bytes()).hexdigest())
            self.assertEqual((self.root / "timers").read_text().splitlines(), ["Baseline", "Kernel"])
            (self.root / "timers").unlink()

        def exported_files() -> dict[Path, bytes]:
            return {path: path.read_bytes() for path in report.parent.rglob("*") if path.is_file()}

        verified = exported_files()
        self.trial("result", "t0", "--correctness", "pass")
        for invalid in ("inf", "-1", "nan"):
            self.trial("measure", "out/", *OP, "--atol", invalid, ok=False)
            self.assertEqual(exported_files(), verified)
        self.put("pip", """
            #!/bin/sh
            mkdir "$6"
            echo 'def forward(x): return x' > "$6/my_kernel.py"
        """)
        self.trial("measure", "out/", *OP, ok=False)
        self.assertEqual(exported_files(), verified)
        self.assertFalse(list(self.root.glob(".finalize-*")))
        self.assertFalse((self.root / "timers").exists())
        self.put("kernel-builder", "#!/bin/sh\nexit 1")
        self.trial("measure", "out/", *OP, ok=False)
        self.assertEqual(exported_files(), verified)
        self.assertFalse(list(self.root.glob(".finalize-*")))
        self.trial("finalize", "out/")
        self.assertFalse(report.exists())
        self.assertEqual((self.root / "out/my_kernel.py").read_bytes(),
                         (self.root / "trials/demo/t0/my_kernel.py").read_bytes())

    def unlock_directories(self) -> None:
        for parent, directories, _ in os.walk(self.root):
            for name in directories:
                directory = Path(parent, name)
                if not directory.is_symlink():
                    directory.chmod(0o755)

    def test_read_only_source_directories_do_not_block_cleanup(self) -> None:
        self.addCleanup(self.unlock_directories)
        outside = self.root / "outside"
        outside.mkdir()
        outside.chmod(0o555)
        self.put("src/include/kernel.h", "#pragma once")
        (self.root / "src/include").chmod(0o555)
        self.save_pair()
        self.trial("finalize", "out/")
        (self.root / "out/link").symlink_to(outside, target_is_directory=True)
        self.trial("result", "t0", "--correctness", "fail")
        self.assertNotIn("Warning", self.trial("finalize", "out/"))
        self.assertIn("t1", (self.root / "out/my_kernel.py").read_text())
        self.assertEqual(outside.stat().st_mode & 0o777, 0o555)
        self.assertFalse(list(self.root.glob(".finalize-*")))
        self.put("kernel-builder", "#!/bin/sh\nexit 7")
        log = self.trial("measure", "out/", *OP, ok=False)
        self.assertIn("non-zero exit status 7", log)
        self.assertNotIn("Permission denied", log)
        self.assertFalse(list(self.root.glob(".finalize-*")))

    def test_cleanup_failure_keeps_the_export_outcome(self) -> None:
        self.save_pair()
        self.trial("finalize", "out/")
        self.trial("result", "t0", "--correctness", "fail")
        self.put("sitecustomize.py", """
            import shutil
            def fail(path, *args, **kwargs):
                raise OSError("cleanup refused")
            shutil.rmtree = fail
        """)
        log = self.trial("finalize", "out/")
        leftover, = self.root.glob(".finalize-*")
        self.assertIn("cleanup refused", log)
        self.assertIn(leftover.name, log)
        self.assertIn("t1", (self.root / "out/my_kernel.py").read_text())
        self.put("kernel-builder", "#!/bin/sh\nexit 7")
        log = self.trial("measure", "out/", *OP, ok=False)
        self.assertIn("non-zero exit status 7", log)
        self.assertIn("t1", (self.root / "out/my_kernel.py").read_text())

    def test_profile_inputs_and_counter_availability(self) -> None:
        self.put("perf", """
            #!/bin/sh
            if [ "$2" = echo ]; then exit 0; fi
            shift 4
            "$@" || exit "$?"
            cat counters >&2
        """)
        self.put("my_kernel.py", """
            from pathlib import Path
            def forward(x): Path("ran").write_text(str(x))
        """)
        self.put("counters", """
            100 cycles
            50 instructions
            10 L1-dcache-loads
            0 L1-dcache-load-misses
            <not supported> LLC-loads
            0 branch-instructions
            2 branch-misses
        """)
        self.put("bad.py", "def get_inputs(): raise RuntimeError('workload error')")
        for args in ((), ("--baseline", "missing.py"), ("--baseline", "bad.py")):
            self.cli("cpu_profiler", *OP, *args, ok=False)
            self.assertFalse((self.root / "ran").exists())
        log = self.cli("cpu_profiler", *OP, "--baseline", self.baseline)
        self.assertEqual((self.root / "ran").read_text(), "[1]")
        self.assertRegex(log, r"L1 miss rate:\s+0\.0%")
        self.assertRegex(log, r"LLC miss rate:\s+unavailable")
        self.assertRegex(log, r"Branch miss rate:\s+unavailable")
        self.assertNotIn("prefetch", log)
        self.put("counters", """
            100 cycles
            175 instructions
            10 L1-dcache-loads
            2 L1-dcache-load-misses
            4 LLC-loads
            1 LLC-load-misses
            200 branch-instructions
            2 branch-misses
        """)
        log = self.cli("cpu_profiler", *OP, "--synthetic")
        self.assertIn("synthetic", log.lower())
        self.assertEqual((self.root / "ran").read_text(), "synthetic")
        for value in ("1.75", "20.0%", "25.0%", "1.0%"):
            self.assertIn(value, log)


if __name__ == "__main__":
    unittest.main()
