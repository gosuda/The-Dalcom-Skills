#!/usr/bin/env python3
"""Regression tests for inspect_branch_ci.py live-head and completeness rules.

Stdlib only. Uses local gh/glab stubs on PATH and never hits the network.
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

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "inspect_branch_ci.py"
SHA_A = "a" * 40
SHA_B = "b" * 40

GH_STUB = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json
    import os
    import sys
    from urllib.parse import parse_qs, urlparse

    args = sys.argv[1:]
    with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")
    cfg = json.loads(os.environ["STUB_CONFIG"])

    def emit(spec):
        if isinstance(spec, dict) and ("rc" in spec or "stderr" in spec):
            if spec.get("stdout"):
                sys.stdout.write(spec["stdout"])
            if spec.get("stderr"):
                sys.stderr.write(spec["stderr"])
            sys.exit(spec.get("rc", 0))
        sys.stdout.write(json.dumps(spec))
        sys.exit(0)

    def next_ref():
        path = os.environ["STUB_REF_COUNTER"]
        try:
            idx = int(open(path, encoding="utf-8").read().strip() or "0")
        except FileNotFoundError:
            idx = 0
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(str(idx + 1))
        shas = cfg.get("ref_shas") or ["a" * 40]
        return shas[min(idx, len(shas) - 1)]

    if args[:2] == ["repo", "view"]:
        emit({"nameWithOwner": "owner/repo"})

    if args[:1] == ["api"] and len(args) > 1 and args[1] == "graphql":
        sys.stdin.read()
        emit({"data": {"repository": {"pullRequests": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}}}})

    if args[:1] == ["api"] and len(args) > 1:
        endpoint = args[1]
        if "/git/ref/heads/" in endpoint:
            emit({"object": {"sha": next_ref()}})
        if "/jobs?" in endpoint:
            emit(cfg.get("run_jobs", {"jobs": []}))
        if "/actions/runs?" in endpoint:
            page = int(parse_qs(urlparse(endpoint).query).get("page", ["1"])[0])
            pages = cfg.get("runs_pages") or []
            emit(pages[page - 1] if 1 <= page <= len(pages) else {"total_count": 0, "workflow_runs": []})

    if args[:2] == ["run", "view"]:
        emit({"rc": 0, "stdout": cfg.get("log_failed", "boom log\\n")})

    emit({"rc": 99, "stderr": f"unexpected gh args: {args}\\n"})
    """
)

GLAB_STUB = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json
    import os
    import sys

    args = sys.argv[1:]
    with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")
    cfg = json.loads(os.environ["STUB_CONFIG"])

    def emit(spec):
        if isinstance(spec, dict) and ("rc" in spec or "stderr" in spec):
            if spec.get("stdout"):
                sys.stdout.write(spec["stdout"])
            if spec.get("stderr"):
                sys.stderr.write(spec["stderr"])
            sys.exit(spec.get("rc", 0))
        sys.stdout.write(json.dumps(spec))
        sys.exit(0)

    def next_ref():
        path = os.environ["STUB_REF_COUNTER"]
        try:
            idx = int(open(path, encoding="utf-8").read().strip() or "0")
        except FileNotFoundError:
            idx = 0
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(str(idx + 1))
        shas = cfg.get("ref_shas") or ["a" * 40]
        return shas[min(idx, len(shas) - 1)]

    if args[:1] == ["api"]:
        endpoint = ""
        for part in args[1:]:
            if part.startswith("projects/"):
                endpoint = part
                break
        if "/repository/branches/" in endpoint:
            emit({"commit": {"id": next_ref()}})
        if "/jobs/" in endpoint and endpoint.endswith("/trace"):
            emit({"rc": 0, "stdout": cfg.get("trace", "boom trace\\n")})
        if "/pipelines/" in endpoint and "/jobs" in endpoint:
            emit(cfg.get("jobs", []))
        if "/pipelines?" in endpoint:
            emit(cfg.get("pipelines", []))
        if "/merge_requests" in endpoint:
            emit([])

    emit({"rc": 99, "stderr": f"unexpected glab args: {args}\\n"})
    """
)


def _gh_run(run_id: int, conclusion: str | None = "success") -> dict[str, object]:
    return {
        "id": run_id,
        "workflow_id": 1000 + run_id,
        "name": f"wf-{run_id}",
        "head_sha": SHA_A,
        "status": "completed",
        "conclusion": conclusion,
        "run_attempt": 1,
        "updated_at": "2026-12-09T01:00:00Z",
        "html_url": f"https://example.test/runs/{run_id}",
    }


def _gl_pipeline(status: str = "success") -> dict[str, object]:
    return {"id": 42, "sha": SHA_A, "status": status, "web_url": "https://example.test/pipelines/42"}


def _gl_job(job_id: int, status: str = "success") -> dict[str, object]:
    return {
        "id": job_id,
        "name": f"job-{job_id}",
        "stage": "test",
        "status": status,
        "allow_failure": False,
        "web_url": f"https://example.test/jobs/{job_id}",
    }


class BranchCiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        for name, source in (("gh", GH_STUB), ("glab", GLAB_STUB)):
            path = self.bin_dir / name
            path.write_text(source, encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
        self.log_file = self.root / "calls.jsonl"
        self.counter_file = self.root / "ref-counter.txt"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_cli(self, args: list[str], config: dict[str, object]) -> subprocess.CompletedProcess[str]:
        if self.log_file.exists():
            self.log_file.unlink()
        self.counter_file.write_text("0", encoding="utf-8")
        env = os.environ.copy()
        env["PATH"] = f"{self.bin_dir}{os.pathsep}{env.get('PATH', '')}"
        env["STUB_LOG"] = str(self.log_file)
        env["STUB_CONFIG"] = json.dumps(config)
        env["STUB_REF_COUNTER"] = str(self.counter_file)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
        )

    def _calls(self) -> list[list[str]]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)
            for line in self.log_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def _called(self, needle: str) -> bool:
        return any(needle in part for call in self._calls() for part in call)

    @staticmethod
    def _github_args(expected_sha: str | None) -> list[str]:
        args = ["--provider", "github", "--repo", "owner/repo", "--branch", "main", "--json"]
        if expected_sha is not None:
            args += ["--head-sha", expected_sha]
        return args

    @staticmethod
    def _gitlab_args(expected_sha: str | None) -> list[str]:
        args = [
            "--provider", "gitlab",
            "--host", "gitlab.example.com",
            "--project", "group/project",
            "--branch", "main",
            "--json",
        ]
        if expected_sha is not None:
            args += ["--head-sha", expected_sha]
        return args

    def test_stable_github_passing_is_green_with_and_without_expected_sha(self) -> None:
        for label, expected in (("without pin", None), ("with pin", SHA_A)):
            with self.subTest(case=label):
                proc = self._run_cli(
                    self._github_args(expected),
                    {"ref_shas": [SHA_A], "runs_pages": [{"total_count": 1, "workflow_runs": [_gh_run(11)]}]},
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["verdict"], "green")
                self.assertEqual(payload["expected_head_sha"], SHA_A)
                self.assertEqual(payload["observed_head_sha"], SHA_A)
                self.assertEqual(payload["workflows"][0]["id"], 11)

    def test_initial_github_mismatch_is_unrelated_and_collects_nothing(self) -> None:
        proc = self._run_cli(
            self._github_args(SHA_A),
            {"ref_shas": [SHA_B], "runs_pages": [{"total_count": 1, "workflow_runs": [_gh_run(11)]}]},
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "unrelated")
        self.assertEqual(payload["expected_head_sha"], SHA_A)
        self.assertEqual(payload["observed_head_sha"], SHA_B)
        self.assertEqual(payload["existing_ci_fix_prs"], [])
        self.assertEqual(payload["workflows"], [])
        self.assertFalse(self._called("actions/runs?"))

    def test_github_branch_moving_during_inspection_is_unrelated_without_repair(self) -> None:
        for label, expected in (("with pin", SHA_A), ("without pin", None)):
            with self.subTest(case=label):
                proc = self._run_cli(
                    self._github_args(expected),
                    {"ref_shas": [SHA_A, SHA_B], "runs_pages": [{"total_count": 1, "workflow_runs": [_gh_run(11)]}]},
                )
                self.assertEqual(proc.returncode, 2, proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["verdict"], "unrelated")
                self.assertEqual(payload["expected_head_sha"], SHA_A)
                self.assertEqual(payload["observed_head_sha"], SHA_B)
                self.assertEqual(payload["existing_ci_fix_prs"], [])
                self.assertEqual(payload["failing_runs"], [])
                self.assertEqual(payload["workflows"][0]["id"], 11)

    def test_github_drift_during_repair_fetch_is_unrelated_without_repair(self) -> None:
        proc = self._run_cli(
            self._github_args(SHA_A),
            {"ref_shas": [SHA_A, SHA_B], "runs_pages": [{"total_count": 1, "workflow_runs": [_gh_run(11)]}]},
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "unrelated")
        self.assertEqual(payload["expected_head_sha"], SHA_A)
        self.assertEqual(payload["observed_head_sha"], SHA_B)
        self.assertEqual(payload["existing_ci_fix_prs"], [])
        self.assertEqual(payload["ineligible_ci_fix_prs"], [])
        self.assertEqual(payload["failing_runs"], [])
        self.assertTrue(self._called("graphql"))

    def test_truncated_github_page_cannot_be_green(self) -> None:
        proc = self._run_cli(
            self._github_args(SHA_A),
            {"ref_shas": [SHA_A], "runs_pages": [{"total_count": 2, "workflow_runs": [_gh_run(11)]}]},
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn('"green"', proc.stdout)
        self.assertIn("incomplete_fetch", proc.stderr)

    def test_malformed_github_run_identity_cannot_be_green(self) -> None:
        missing_id = _gh_run(11)
        del missing_id["id"]
        cases: list[tuple[str, list[dict[str, object]]]] = [
            ("missing id", [missing_id]),
            ("duplicate identity", [_gh_run(11), _gh_run(11)]),
        ]
        for label, runs in cases:
            with self.subTest(case=label):
                proc = self._run_cli(
                    self._github_args(SHA_A),
                    {"ref_shas": [SHA_A], "runs_pages": [{"total_count": len(runs), "workflow_runs": runs}]},
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertNotIn('"green"', proc.stdout)
                self.assertIn("malformed_payload", proc.stderr)

    def test_complete_multipage_github_passing_is_green(self) -> None:
        page_one = [_gh_run(run_id) for run_id in range(1, 101)]
        proc = self._run_cli(
            self._github_args(SHA_A),
            {
                "ref_shas": [SHA_A],
                "runs_pages": [
                    {"total_count": 101, "workflow_runs": page_one},
                    {"total_count": 101, "workflow_runs": [_gh_run(101)]},
                ],
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "green")
        self.assertEqual(len(payload["workflows"]), 101)

    def test_real_github_failure_keeps_failed_verdict(self) -> None:
        proc = self._run_cli(
            self._github_args(SHA_A),
            {
                "ref_shas": [SHA_A],
                "runs_pages": [{"total_count": 1, "workflow_runs": [_gh_run(11, conclusion="failure")]}],
                "run_jobs": {"jobs": [{"id": 501, "name": "test", "conclusion": "failure", "html_url": "https://example.test/jobs/501"}]},
                "log_failed": "boom failure log\n",
            },
        )
        self.assertEqual(proc.returncode, 1, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "failed")
        self.assertEqual(payload["failing_runs"][0]["run_id"], 11)
        self.assertIn("boom failure log", payload["failing_runs"][0]["log_excerpt"])

    def test_stable_gitlab_passing_is_green_with_and_without_expected_sha(self) -> None:
        for label, expected in (("without pin", None), ("with pin", SHA_A)):
            with self.subTest(case=label):
                proc = self._run_cli(
                    self._gitlab_args(expected),
                    {"ref_shas": [SHA_A], "pipelines": [_gl_pipeline()], "jobs": [_gl_job(1)]},
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["verdict"], "green")
                self.assertEqual(payload["expected_head_sha"], SHA_A)
                self.assertEqual(payload["observed_head_sha"], SHA_A)
                self.assertEqual(payload["jobs"][0]["id"], 1)

    def test_initial_gitlab_mismatch_is_unrelated_and_collects_nothing(self) -> None:
        proc = self._run_cli(
            self._gitlab_args(SHA_A),
            {"ref_shas": [SHA_B], "pipelines": [_gl_pipeline()], "jobs": [_gl_job(1)]},
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "unrelated")
        self.assertEqual(payload["expected_head_sha"], SHA_A)
        self.assertEqual(payload["observed_head_sha"], SHA_B)
        self.assertEqual(payload["existing_ci_fix_mrs"], [])
        self.assertEqual(payload["jobs"], [])
        self.assertFalse(self._called("/pipelines?"))

    def test_gitlab_branch_moving_during_inspection_is_unrelated_without_repair(self) -> None:
        proc = self._run_cli(
            self._gitlab_args(SHA_A),
            {"ref_shas": [SHA_A, SHA_B], "pipelines": [_gl_pipeline()], "jobs": [_gl_job(1)]},
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "unrelated")
        self.assertEqual(payload["expected_head_sha"], SHA_A)
        self.assertEqual(payload["observed_head_sha"], SHA_B)
        self.assertEqual(payload["existing_ci_fix_mrs"], [])
        self.assertEqual(payload["failing_runs"], [])
        self.assertEqual([job["id"] for job in payload["jobs"]], [1])

    def test_malformed_gitlab_job_identity_cannot_be_green(self) -> None:
        missing_id: dict[str, object] = {"name": "build", "stage": "test", "status": "success", "allow_failure": False}
        cases: list[tuple[str, list[object]]] = [
            ("missing id", [missing_id]),
            ("null sibling", [None, _gl_job(1)]),
            ("duplicate id", [_gl_job(1), _gl_job(1)]),
        ]
        for label, jobs in cases:
            with self.subTest(case=label):
                proc = self._run_cli(
                    self._gitlab_args(SHA_A),
                    {"ref_shas": [SHA_A], "pipelines": [_gl_pipeline()], "jobs": jobs},
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertNotIn('"green"', proc.stdout)
                self.assertIn("malformed_payload", proc.stderr)

    def test_real_gitlab_failure_keeps_failed_verdict(self) -> None:
        proc = self._run_cli(
            self._gitlab_args(SHA_A),
            {
                "ref_shas": [SHA_A],
                "pipelines": [_gl_pipeline(status="failed")],
                "jobs": [_gl_job(9, status="failed")],
                "trace": "boom gitlab trace\n",
            },
        )
        self.assertEqual(proc.returncode, 1, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "failed")
        self.assertEqual(payload["failing_runs"][0]["pipeline_id"], 42)
        self.assertEqual(payload["failing_runs"][0]["failed_jobs"][0]["id"], 9)


if __name__ == "__main__":
    unittest.main()
