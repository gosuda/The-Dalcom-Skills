#!/usr/bin/env python3
"""Regression tests for inspect_pr_checks.py and inspect_mr_checks.py.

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

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
PR_HELPER = SCRIPTS_DIR / "inspect_pr_checks.py"
MR_HELPER = SCRIPTS_DIR / "inspect_mr_checks.py"

GH_STUB = textwrap.dedent(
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
        if spec.get("stdout"):
            sys.stdout.write(spec["stdout"])
        if spec.get("stderr"):
            sys.stderr.write(spec["stderr"])
        sys.exit(spec.get("rc", 0))

    def _prior_matching(prefix):
        count = 0
        try:
            with open(os.environ["STUB_LOG"], encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    try:
                        call = json.loads(line)
                    except ValueError:
                        continue
                    if call[:len(prefix)] == list(prefix):
                        count += 1
        except FileNotFoundError:
            return 0
        return max(0, count - 1)

    if args[:2] == ["auth", "status"]:
        emit(cfg.get("auth_status", {"rc": 0}))

    if args[:2] == ["repo", "view"]:
        emit(cfg.get("repo_view", {
            "rc": 0,
            "stdout": json.dumps({
                "nameWithOwner": "owner/repo",
                "url": "https://github.com/owner/repo",
            }),
        }))

    if args[:2] == ["pr", "view"]:
        if "pr_view_sequence" in cfg:
            sequence = cfg["pr_view_sequence"]
            index = _prior_matching(["pr", "view"])
            if index >= len(sequence):
                index = len(sequence) - 1
            emit(sequence[index])
        elif "pr_view" in cfg:
            emit(cfg["pr_view"])
        emit({"rc": 0, "stdout": json.dumps({
            "number": cfg.get("pr_number") or 12,
            "headRefOid": cfg.get("head_sha") or "a" * 40,
        })})

    if args[:2] == ["pr", "checks"]:
        if "checks_first_error" in cfg and _prior_matching(["pr", "checks"]) == 0:
            emit(cfg["checks_first_error"])
        elif "checks_spec" in cfg:
            emit(cfg["checks_spec"])
        emit({"rc": 0, "stdout": json.dumps(cfg.get("checks", []))})

    if args[:2] == ["run", "view"]:
        run_id = args[2] if len(args) > 2 else ""
        if "--json" in args:
            emit(cfg.get("run_meta", {}).get(run_id, {
                "rc": 0,
                "stdout": json.dumps({
                    "conclusion": "failure",
                    "status": "completed",
                    "workflowName": "CI",
                    "name": "CI",
                    "event": "pull_request",
                    "headBranch": "feature",
                    "headSha": "deadbeef1234",
                    "url": f"https://github.com/owner/repo/actions/runs/{run_id}",
                }),
            }))
        if "--log" in args:
            if "--job" in args:
                job_id = args[args.index("--job") + 1]
                key = f"{run_id}:{job_id}"
                spec = cfg.get("run_job_logs", {}).get(key)
                if spec is None:
                    spec = {"rc": 1, "stderr": f"no job log for {key}\\n"}
                emit(spec)
            spec = cfg.get("run_logs", {}).get(run_id)
            if spec is None:
                spec = {"rc": 1, "stderr": f"no run log for {run_id}\\n"}
            emit(spec)

    if args[:1] == ["api"]:
        endpoint = args[-1]
        spec = cfg.get("api_logs", {}).get(endpoint)
        if spec is None:
            spec = {"rc": 1, "stderr": f"not found: {endpoint}\\n"}
        emit(spec)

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
        if spec.get("stdout"):
            sys.stdout.write(spec["stdout"])
        if spec.get("stderr"):
            sys.stderr.write(spec["stderr"])
        sys.exit(spec.get("rc", 0))

    if args[:2] == ["auth", "status"]:
        emit({"rc": 0})

    if args[:1] == ["api"]:
        endpoint = ""
        for part in args[1:]:
            if part.startswith("projects/"):
                endpoint = part
                break
        if endpoint.endswith("/merge_requests/1"):
            emit({"rc": 0, "stdout": json.dumps(cfg["mr"])})
        if endpoint.endswith("/pipelines/42/jobs"):
            emit({"rc": 0, "stdout": json.dumps(cfg["jobs"])})
        if "/jobs/" in endpoint and endpoint.endswith("/trace"):
            job_id = endpoint.split("/jobs/")[1].split("/trace")[0]
            spec = cfg.get("traces", {}).get(job_id, {"rc": 0, "stdout": ""})
            emit(spec)

    emit({"rc": 99, "stderr": f"unexpected glab args: {args}\\n"})
    """
)


class InspectChecksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo_dir = self.root / "repo"
        self.repo_dir.mkdir()
        subprocess.run(
            ["git", "init", "-q"], cwd=self.repo_dir, check=True
        )
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        for name, source in (("gh", GH_STUB), ("glab", GLAB_STUB)):
            path = self.bin_dir / name
            path.write_text(source, encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
        self.log_file = self.root / "calls.jsonl"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_helper(
        self, script: Path, args: list[str], config: dict
    ) -> subprocess.CompletedProcess[str]:
        if self.log_file.exists():
            self.log_file.unlink()
        env = os.environ.copy()
        env["PATH"] = f"{self.bin_dir}{os.pathsep}{env.get('PATH', '')}"
        env["STUB_LOG"] = str(self.log_file)
        env["STUB_CONFIG"] = json.dumps(config)
        return subprocess.run(
            [sys.executable, str(script), *args],
            capture_output=True,
            text=True,
            env=env,
        )

    def _calls(self) -> list[list[str]]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)
            for line in self.log_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def test_two_failing_jobs_report_own_markers_in_either_order(self) -> None:
        tests_check = {
            "name": "tests",
            "state": "COMPLETED",
            "conclusion": "FAILURE",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
        }
        lint_check = {
            "name": "lint",
            "state": "COMPLETED",
            "conclusion": "FAILURE",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/11",
        }
        lint_log = "\n".join([f"lint line {i}" for i in range(180)] + ["lint error: lint_b"])
        run_wide_log = "\n".join([
            "tests\tRun tests\ttests error: test_a",
            *[f"lint\tRun lint\tlint line {i}" for i in range(180)],
            "lint\tRun lint\tlint error: lint_b",
        ])

        for label, order in (("forward", [tests_check, lint_check]), ("reversed", [lint_check, tests_check])):
            with self.subTest(order=label):
                proc = self._run_helper(
                    PR_HELPER,
                    ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
                    {
                        "checks": order,
                        "run_job_logs": {
                            "7:10": {"rc": 0, "stdout": "tests error: test_a\n"},
                            "7:11": {"rc": 0, "stdout": lint_log + "\n"},
                        },
                        "run_logs": {
                            "7": {"rc": 0, "stdout": run_wide_log + "\n"},
                        },
                    },
                )
                self.assertEqual(proc.returncode, 1)
                payload = json.loads(proc.stdout)
                by_name = {item["name"]: item for item in payload["results"]}
                self.assertEqual(by_name["tests"]["status"], "ok")
                self.assertIn("tests error: test_a", by_name["tests"]["logSnippet"])
                self.assertNotIn("lint error: lint_b", by_name["tests"]["logSnippet"])

                self.assertEqual(by_name["lint"]["status"], "ok")
                self.assertIn("lint error: lint_b", by_name["lint"]["logSnippet"])
                self.assertNotIn("tests error: test_a", by_name["lint"]["logSnippet"])

                # No run-wide --log call should have occurred when job IDs are present.
                run_wide_calls = [
                    c for c in self._calls()
                    if c[:2] == ["run", "view"] and "--log" in c and "--job" not in c
                ]
                self.assertEqual(run_wide_calls, [])

    def test_external_and_other_repo_urls_skip_local_lookup(self) -> None:
        checks = [
            {
                "name": "external-build",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://build.example.org/runs/7",
            },
            {
                "name": "other-repo",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/other/repo/actions/runs/7/job/10",
            },
            {
                "name": "wrong-host-actions",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.example.org/owner/repo/actions/runs/7/job/10",
            },
            {
                "name": "non-actions-runs-path",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/runs/7",
            },
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
            {
                "checks": checks,
                "run_logs": {"7": {"rc": 0, "stdout": "unrelated error: should_not_leak\n"}},
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(len(payload["results"]), len(checks))
        for original, item in zip(checks, payload["results"]):
            self.assertEqual(item["status"], "external")
            self.assertEqual(item["detailsUrl"], original["detailsUrl"])
            self.assertIsNone(item["runId"])
            self.assertIsNone(item["jobId"])

        lookups = [
            c for c in self._calls()
            if c[:2] == ["run", "view"] or c[:1] == ["api"]
        ]
        self.assertEqual(lookups, [])

    def test_unavailable_job_log_cannot_inherit_sibling_failure(self) -> None:
        checks = [
            {
                "name": "tests",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
            },
            {
                "name": "lint",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/11",
            },
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
            {
                "checks": checks,
                "run_job_logs": {
                    "7:10": {"rc": 1, "stderr": "job log unavailable\n"},
                    "7:11": {"rc": 0, "stdout": "lint error: lint_b\n"},
                },
                "api_logs": {
                    "/repos/owner/repo/actions/jobs/10/logs": {"rc": 1, "stderr": "404 Not Found\n"},
                },
                "run_logs": {
                    "7": {"rc": 0, "stdout": "lint\tRun lint\tlint error: lint_b\n"},
                },
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        by_name = {item["name"]: item for item in payload["results"]}
        self.assertEqual(by_name["tests"]["status"], "log_unavailable")
        self.assertNotIn("logSnippet", by_name["tests"])
        self.assertEqual(by_name["lint"]["status"], "ok")
        self.assertIn("lint error: lint_b", by_name["lint"]["logSnippet"])

        run_wide_calls = [
            c for c in self._calls()
            if c[:2] == ["run", "view"] and "--log" in c and "--job" not in c
        ]
        self.assertEqual(run_wide_calls, [])

    def test_pr_empty_and_pending_job_logs_have_explicit_status(self) -> None:
        checks = [
            {
                "name": "empty-job",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/20",
            },
            {
                "name": "pending-job",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/21",
            },
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
            {
                "checks": checks,
                "run_job_logs": {
                    "7:20": {"rc": 0, "stdout": "   \n"},
                    "7:21": {"rc": 1, "stderr": "run 7 is still in progress\n"},
                },
                "api_logs": {
                    "/repos/owner/repo/actions/jobs/20/logs": {"rc": 0, "stdout": ""},
                    "/repos/owner/repo/actions/jobs/21/logs": {
                        "rc": 1,
                        "stderr": "log will be available when it is complete\n",
                    },
                },
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        by_name = {item["name"]: item for item in payload["results"]}
        self.assertEqual(by_name["empty-job"]["status"], "log_unavailable")
        self.assertNotIn("logSnippet", by_name["empty-job"])
        self.assertEqual(by_name["pending-job"]["status"], "log_pending")
        self.assertNotIn("logSnippet", by_name["pending-job"])

    def test_pr_run_only_url_requires_exact_job_attribution(self) -> None:
        checks = [
            {
                "name": "tests",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7",
            },
            {
                "name": "missing-job",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/owner/repo/actions/runs/7",
            },
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
            {
                "checks": checks,
                "run_logs": {
                    "7": {
                        "rc": 0,
                        "stdout": (
                            "tests\tRun tests\ttests error: test_a\n"
                            "lint\tRun lint\tlint error: lint_b\n"
                        ),
                    }
                },
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        by_name = {item["name"]: item for item in payload["results"]}
        self.assertEqual(by_name["tests"]["status"], "ok")
        self.assertIn("tests error: test_a", by_name["tests"]["logSnippet"])
        self.assertNotIn("lint error: lint_b", by_name["tests"]["logSnippet"])

        self.assertEqual(by_name["missing-job"]["status"], "log_unavailable")
        self.assertNotIn("logSnippet", by_name["missing-job"])

    def test_pr_job_api_fallback_uses_bound_host(self) -> None:
        checks = [
            {
                "name": "tests",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://ghes.example.com/org/proj/actions/runs/7/job/10",
            }
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "12", "--json"],
            {
                "repo_view": {
                    "rc": 0,
                    "stdout": json.dumps({
                        "nameWithOwner": "org/proj",
                        "url": "https://ghes.example.com/org/proj",
                    }),
                },
                "checks": checks,
                "run_job_logs": {
                    "7:10": {"rc": 1, "stderr": "still in progress\n"},
                },
                "api_logs": {
                    "/repos/org/proj/actions/jobs/10/logs": {
                        "rc": 0,
                        "stdout": "job api error: boom\n",
                    }
                },
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        item = payload["results"][0]
        self.assertEqual(item["status"], "ok")
        self.assertIn("job api error: boom", item["logSnippet"])
        api_calls = [c for c in self._calls() if c[:1] == ["api"]]
        self.assertEqual(
            api_calls,
            [["api", "--hostname", "ghes.example.com", "/repos/org/proj/actions/jobs/10/logs"]],
        )

    def test_pr_json_verdict_matrix_never_green_without_complete_passing_head_bound_set(self) -> None:
        def make_check(name, state, conclusion, bucket, job_id=10):
            url = f"https://github.com/owner/repo/actions/runs/7/job/{job_id}"
            return {
                "name": name,
                "state": state,
                "conclusion": conclusion,
                "bucket": bucket,
                "detailsUrl": url,
                "link": url,
            }

        pass_check = make_check("tests", "COMPLETED", "SUCCESS", "pass", 10)
        pending_check = make_check("lint", "IN_PROGRESS", "", "pending", 11)
        skipped_check = make_check("skipped-tests", "COMPLETED", "SKIPPED", "skipping", 12)
        skipped_check.pop("bucket", None)
        unknown_check = make_check("mystery", "COMPLETED", "UNKNOWN", "unknown", 10)
        unnamed_pass_check = make_check("", "COMPLETED", "SUCCESS", "pass", 10)
        head_sha = "a" * 40
        cases = [
            ("pass", [pass_check], {}, "green", 0, head_sha),
            ("empty", [], {}, "missing", 2, head_sha),
            ("pending", [pending_check], {}, "running", 2, head_sha),
            ("pass+pending", [pass_check, pending_check], {}, "running", 2, head_sha),
            ("skipped-only", [skipped_check], {}, "skipped", 2, head_sha),
            ("pass+skipped", [pass_check, skipped_check], {}, "skipped", 2, head_sha),
            ("unknown", [unknown_check], {}, "missing", 2, head_sha),
            ("unnamed-pass", [unnamed_pass_check], {}, "missing", 2, head_sha),
            (
                "head-unresolved",
                [pass_check],
                {
                    "pr_view": {
                        "rc": 0,
                        "stdout": json.dumps({"number": 9, "headRefOid": ""}),
                    }
                },
                "missing",
                2,
                "",
            ),
            (
                "head-moved",
                [pass_check],
                {
                    "pr_view_sequence": [
                        {
                            "rc": 0,
                            "stdout": json.dumps({"number": 9, "headRefOid": "a" * 40}),
                        },
                        {
                            "rc": 0,
                            "stdout": json.dumps({"number": 9, "headRefOid": "b" * 40}),
                        },
                    ]
                },
                "missing",
                2,
                "a" * 40,
            ),
        ]
        failure = make_check("external-build", "COMPLETED", "FAILURE", "fail")
        failure["link"] = "https://build.example.org/runs/7"
        failure["detailsUrl"] = "https://build.example.org/runs/7"
        cases.extend([("failed+" + label, [failure], config, verdict, code, sha) for label, _, config, verdict, code, sha in cases if label in {"head-moved", "head-unresolved"}])
        for label, checks, extra_config, expected_verdict, expected_code, expected_head_sha in cases:
            with self.subTest(case=label):
                config = {"pr_number": 9, "checks": checks}
                config.update(extra_config)
                proc = self._run_helper(
                    PR_HELPER,
                    ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
                    config,
                )
                self.assertEqual(proc.returncode, expected_code, proc.stdout + proc.stderr)
                self.assertEqual(proc.stderr, "")
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["verdict"], expected_verdict)
                self.assertEqual(payload["pr"], "9")
                self.assertEqual(payload["headSha"], expected_head_sha)
                if label.startswith("failed+"):
                    self.assertTrue(payload["note"])
                    self.assertEqual(payload["results"][0]["name"], failure["name"])

    def test_pr_json_failed_verdict_preserves_failure_results(self) -> None:
        details_url = "https://build.example.org/runs/7"
        checks = [
            {
                "name": "external-build",
                "state": "COMPLETED",
                "conclusion": "FAILURE",
                "bucket": "fail",
                "detailsUrl": details_url,
                "link": details_url,
            }
        ]
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
            {"pr_number": 9, "checks": checks},
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "failed")
        self.assertEqual(payload["pr"], "9")
        self.assertEqual(payload["headSha"], "a" * 40)
        self.assertFalse(payload.get("error"))
        self.assertEqual(len(payload["results"]), 1)
        item = payload["results"][0]
        self.assertEqual(item["name"], "external-build")
        self.assertEqual(item["status"], "external")
        self.assertEqual(item["detailsUrl"], details_url)

    def test_pr_json_provider_and_parse_errors_are_unavailable_not_failed(self) -> None:
        pass_check = {
            "name": "tests",
            "state": "COMPLETED",
            "conclusion": "SUCCESS",
            "bucket": "pass",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
            "link": "https://github.com/owner/repo/actions/runs/7/job/10",
        }

        with self.subTest(case="transport"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
                {
                    "pr_number": 9,
                    "checks_spec": {"rc": 1, "stderr": "provider transport boom\n"},
                },
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["verdict"], "unavailable")
            self.assertEqual(payload["pr"], "9")
            self.assertEqual(payload["results"], [])
            combined = " ".join([
                str(payload.get("error") or ""),
                str(payload.get("stderr") or ""),
                proc.stderr,
            ])
            self.assertIn("provider transport boom", combined)
            self.assertTrue(payload.get("error") or payload.get("stderr"))

        with self.subTest(case="truncated-json"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
                {
                    "pr_number": 9,
                    "checks_spec": {
                        "rc": 0,
                        "stdout": '[{"name": "tests", "state": "COMPLETED", "conclusion": "SUCCESS"',
                    },
                },
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["verdict"], "unavailable")
            self.assertEqual(payload["pr"], "9")
            self.assertEqual(payload["results"], [])
            combined = " ".join([
                str(payload.get("error") or ""),
                str(payload.get("stderr") or ""),
                proc.stderr,
            ])
            self.assertTrue(
                any(
                    word in combined.lower()
                    for word in ("pars", "json", "decode", "invalid")
                ),
                combined,
            )
            self.assertTrue(payload.get("error") or payload.get("stderr"))

        with self.subTest(case="not-a-git-repo"):
            not_git_dir = self.root / "not-a-git"
            not_git_dir.mkdir(exist_ok=True)
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(not_git_dir), "--pr", "9", "--json"],
                {"pr_number": 9, "checks": [pass_check]},
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["verdict"], "unavailable")
            self.assertEqual(payload["pr"], "9")
            self.assertEqual(payload["results"], [])
            combined = " ".join([
                str(payload.get("error") or ""),
                str(payload.get("stderr") or ""),
                proc.stderr,
            ])
            self.assertTrue(combined.strip())

        with self.subTest(case="missing-pr"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--json"],
                {
                    "pr_view": {
                        "rc": 1,
                        "stderr": "no pull request found for branch feature\n",
                    },
                },
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["verdict"], "unavailable")
            self.assertIsNone(payload.get("pr"))
            self.assertEqual(payload["results"], [])

    def test_pr_json_field_negotiation_uses_bucket_fallback(self) -> None:
        bucket_pass_check = {
            "name": "tests",
            "bucket": "pass",
            "state": "COMPLETED",
            "link": "https://github.com/owner/repo/actions/runs/7/job/10",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
            "startedAt": "2025-01-01T00:00:00Z",
            "completedAt": "2025-01-01T00:01:00Z",
            "workflow": "CI",
        }
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
            {
                "pr_number": 9,
                "checks_first_error": {
                    "rc": 1,
                    "stderr": (
                        'Unknown JSON field "conclusion"\n'
                        "Available fields:\n"
                        "bucket\n"
                        "link\n"
                        "name\n"
                        "state\n"
                        "startedAt\n"
                        "completedAt\n"
                        "workflow\n"
                    ),
                },
                "checks_spec": {"rc": 0, "stdout": json.dumps([bucket_pass_check])},
                "checks": [bucket_pass_check],
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "green")
        self.assertEqual(payload["pr"], "9")
        self.assertEqual(payload["headSha"], "a" * 40)
        pr_checks_calls = [
            c for c in self._calls() if c[:2] == ["pr", "checks"]
        ]
        self.assertGreaterEqual(len(pr_checks_calls), 2)
        self.assertTrue(
            any("bucket" in arg for call in pr_checks_calls[1:] for arg in call)
        )

    def test_pr_json_field_negotiation_parses_available_fields_on_colon_line(self) -> None:
        bucket_pass_check = {
            "name": "tests",
            "bucket": "pass",
            "state": "COMPLETED",
            "link": "https://github.com/owner/repo/actions/runs/7/job/10",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
            "startedAt": "2025-01-01T00:00:00Z",
            "completedAt": "2025-01-01T00:01:00Z",
            "workflow": "CI",
        }
        proc = self._run_helper(
            PR_HELPER,
            ["--repo", str(self.repo_dir), "--pr", "9", "--json"],
            {
                "pr_number": 9,
                "checks_first_error": {
                    "rc": 1,
                    "stderr": (
                        'Unknown JSON field "conclusion"\n'
                        "Available fields: bucket, link, name, state, startedAt, completedAt, workflow\n"
                    ),
                },
                "checks_spec": {"rc": 0, "stdout": json.dumps([bucket_pass_check])},
                "checks": [bucket_pass_check],
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["verdict"], "green")
        self.assertEqual(payload["pr"], "9")
        self.assertEqual(payload["headSha"], "a" * 40)
        pr_checks_calls = [
            c for c in self._calls() if c[:2] == ["pr", "checks"]
        ]
        self.assertGreaterEqual(len(pr_checks_calls), 2)
        self.assertTrue(
            any("bucket" in arg for call in pr_checks_calls[1:] for arg in call)
        )

    def test_pr_human_output_preserved_and_never_green_for_pending(self) -> None:
        pass_check = {
            "name": "tests",
            "state": "COMPLETED",
            "conclusion": "SUCCESS",
            "bucket": "pass",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/10",
            "link": "https://github.com/owner/repo/actions/runs/7/job/10",
        }
        pending_check = {
            "name": "lint",
            "state": "IN_PROGRESS",
            "conclusion": "",
            "bucket": "pending",
            "detailsUrl": "https://github.com/owner/repo/actions/runs/7/job/11",
            "link": "https://github.com/owner/repo/actions/runs/7/job/11",
        }
        external_details_url = "https://build.example.org/runs/7"
        external_check = {
            "name": "external-build",
            "state": "COMPLETED",
            "conclusion": "FAILURE",
            "bucket": "fail",
            "detailsUrl": external_details_url,
            "link": external_details_url,
        }

        with self.subTest(case="pass"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--pr", "9"],
                {"pr_number": 9, "checks": [pass_check]},
            )
            self.assertEqual(proc.returncode, 0)
            self.assertIn("no failing checks detected.", proc.stdout)

        with self.subTest(case="pending"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--pr", "9"],
                {"pr_number": 9, "checks": [pending_check]},
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("verdict running", proc.stdout)

        with self.subTest(case="failing-external"):
            proc = self._run_helper(
                PR_HELPER,
                ["--repo", str(self.repo_dir), "--pr", "9"],
                {"pr_number": 9, "checks": [external_check]},
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("failing checks analyzed", proc.stdout)

    def test_gitlab_empty_and_pending_traces_never_report_ok(self) -> None:
        mr = {
            "state": "opened",
            "sha": "a" * 40,
            "head_pipeline": {
                "id": 42,
                "status": "failed",
                "sha": "a" * 40,
                "ref": "refs/merge-requests/1/head",
                "source": "merge_request_event",
                "web_url": "https://gitlab.example.org/group/proj/-/pipelines/42",
            },
        }
        jobs = [
            {"id": 100, "name": "empty", "stage": "test", "status": "failed", "pipeline": {"id": 42}},
            {"id": 101, "name": "whitespace", "stage": "test", "status": "failed", "pipeline": {"id": 42}},
            {"id": 102, "name": "pending", "stage": "test", "status": "failed", "pipeline": {"id": 42}},
            {"id": 103, "name": "real", "stage": "test", "status": "failed", "pipeline": {"id": 42}},
        ]
        proc = self._run_helper(
            MR_HELPER,
            [
                "--host", "gitlab.example.org",
                "--project", "group/proj",
                "--mr", "1",
                "--repo", str(self.repo_dir),
                "--json",
            ],
            {
                "mr": mr,
                "jobs": jobs,
                "traces": {
                    "100": {"rc": 0, "stdout": ""},
                    "101": {"rc": 0, "stdout": "   \n\t\n"},
                    "102": {"rc": 1, "stderr": "Job is still running\n"},
                    "103": {"rc": 0, "stdout": "pytest error: real_failure\n"},
                },
            },
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        by_name = {item["name"]: item for item in payload["results"]}
        self.assertEqual(by_name["empty"]["log_status"], "log_unavailable")
        self.assertNotIn("logSnippet", by_name["empty"])
        self.assertEqual(by_name["whitespace"]["log_status"], "log_unavailable")
        self.assertNotIn("logSnippet", by_name["whitespace"])
        self.assertEqual(by_name["pending"]["log_status"], "log_pending")
        self.assertNotIn("logSnippet", by_name["pending"])
        self.assertEqual(by_name["real"]["log_status"], "ok")
        self.assertIn("pytest error: real_failure", by_name["real"]["logSnippet"])


if __name__ == "__main__":
    unittest.main()
