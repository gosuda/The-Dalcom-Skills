"""Offline CLI tests. Only the fixture executables are visible on PATH."""
from __future__ import annotations

import json
import secrets
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "plugins/dstack-core/skills/ci-fix/scripts"
HEAD = "a" * 40
OTHER = "b" * 40
PROJECT = ("--host", "gitlab.example", "--project", "org/app")
PR = ("pr_checks", "--pr", "9")
MR = ("mr_checks", "--mr", "9", *PROJECT)
BRANCH = ("branch_ci", "--branch", "main", "--provider")
GITHUB = (*BRANCH, "github", "--repo", "org/app")
GITLAB = (*BRANCH, "gitlab", *PROJECT)
RUN = "https://github.com/org/app/actions/runs/7"
PASS = {"name": "unit", "state": "SUCCESS", "bucket": "pass"}
PROVIDER = r"""#!/bin/sh
set -eu
printf '%s %s\n' "${0##*/}" "$*" >> calls
case "$*" in
  'rev-parse --show-toplevel') pwd ;;
  "auth status --active --hostname ${SIGNED_IN:-none}") ;;
  'auth status --active '*) exit 1 ;;
  'auth status'*) ;;
  'remote get-url --all origin') printf '%s\n' "$ORIGIN" ;;
  'repo view '*) echo upstream/app ;;
  'api '*'repos/fork/app') echo '{"full_name":"fork/app","default_branch":"main"}' ;;
  'api repos/org/app') echo '{"full_name":"org/app","default_branch":"main"}' ;;
  'api --hostname gitlab.example projects/org%2Fapp -X GET --output json')
    echo '{"path_with_namespace":"org/app","default_branch":"main"}' ;;
  'pr view '*|*'/git/ref/heads/main'|*'/repository/branches/main '*)
    sha=$BEFORE
    if [ -f observed ]; then sha=$AFTER; fi
    : >observed
    case "$*" in
      'pr view '*) echo "{\"number\":9,\"headRefOid\":\"$sha\",\"statusCheckRollup\":$ROLLUP,\"url\":\"https://github.com/org/app/pull/9\"}" ;;
      *'/git/ref/'*) echo "{\"object\":{\"sha\":\"$sha\"}}" ;;
      *) echo "{\"commit\":{\"id\":\"$sha\"}}" ;;
    esac ;;
  'pr checks '*)
    if [ "${NEGOTIATE:-}" ] && [ ! -f rejected ]; then
      : >rejected
      printf 'Unknown JSON field\nAvailable fields:\n name\n state\n link\n bucket\n' >&2
      exit 1
    fi
    printf '%s' "$CHECKS"
    exit "${EXIT:-0}" ;;
  'run view 7 '*--json*) echo "{\"headSha\":\"$RUN_HEAD\",\"jobs\":[{\"databaseId\":10},{\"databaseId\":11}],\"conclusion\":\"failure\"}" ;;
  *'/actions/jobs/10/logs'*) printf '%s' "$TRACE"; exit "${TRACE_EXIT:-0}" ;;
  *'/actions/jobs/11/logs'*) echo 'lint error: incorrect indent' ;;
  'run view 7 '*--log*) echo 'sibling error: wrong job' ;;
  *'/actions/runs?'*page=2) printf '%s' "$SECOND" ;;
  *'/actions/runs?'*) printf '%s' "$RUNS" ;;
  *'/actions/runs/7/jobs?'*) echo '{"total_count":1,"jobs":[{"id":10,"conclusion":"failure"}]}' ;;
  'api '*'graphql '*) echo '{"data":{"repository":{"pullRequests":{"nodes":[],"pageInfo":{"hasNextPage":false}}}}}' ;;
  *'/merge_requests/9 '*) echo "{\"sha\":\"$BEFORE\",\"head_pipeline\":$PIPELINE}" ;;
  *'/merge_requests?'*) echo '[]' ;;
  *'/pipelines?'*) echo "[$PIPELINE]" ;;
  *'/pipelines/7/jobs'*) printf '%s' "$JOBS" ;;
  *'/jobs/10/trace'*) printf '%s' "$TRACE"; exit "${TRACE_EXIT:-0}" ;;
  *) echo "Unexpected fixture request $*" >&2; exit 77 ;;
esac
"""


def workflow(run_id: int, conclusion: str = "success") -> dict[str, object]:
    return dict(id=run_id, head_sha=HEAD, workflow_id=run_id, status="completed", conclusion=conclusion)


class InspectionTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in ("git", "gh", "glab"):
            cli = self.root / name
            cli.write_text(PROVIDER)
            cli.chmod(0o700)

    def execute(self, target: tuple[str, ...], code: int, *, machine: bool = True,
                **fixture: str) -> subprocess.CompletedProcess[str]:
        for marker in ("observed", "rejected", "calls"):
            (self.root / marker).unlink(missing_ok=True)
        env = {
            "PATH": str(self.root), "BEFORE": HEAD, "AFTER": HEAD, "RUN_HEAD": HEAD,
            "RUNS": json.dumps(dict(total_count=1, workflow_runs=[workflow(7)])),
            "PIPELINE": json.dumps(dict(id=7, sha=HEAD, status="success")),
            "JOBS": '[{"id":10,"status":"success","allow_failure":false}]',
            "ROLLUP": '[{"name":"unit","status":"COMPLETED","conclusion":"SUCCESS"}]',
            "CHECKS": json.dumps([PASS]), "TRACE": "unit error: assertion failed",
            **fixture,
        }
        script, *args = target
        if machine:
            args.append("--json")
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / f"inspect_{script}.py"), *args],
            cwd=self.root, env=env, capture_output=True, text=True, timeout=90,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("Unexpected fixture request", result.stderr)
        self.calls = (self.root / "calls").read_text()
        return result

    def inspect(self, target: tuple[str, ...], code: int, *, machine: bool = True,
                **fixture: str) -> dict:
        result = self.execute(target, code, machine=machine, **fixture)
        if not machine:
            self.assertIn("green", result.stdout)
            return {}
        record = json.loads(result.stdout)
        if target == PR:
            self.assertIsInstance(record["results"], list)
            self.assertEqual(str(record["pr"]), "9")
            self.assertEqual(record["head_sha"], HEAD)
        return record

    def test_default_branch_uses_the_selected_repository(self) -> None:
        target = ("branch_ci", "--provider", "github")
        for origin in ("git@github.com:fork/app.git", "https://github.com/fork/app",
                       "ssh://git@github.com/fork/app.git"):
            with self.subTest(origin=origin):
                data = self.inspect(target, 0, ORIGIN=origin)
                self.assertEqual(data["target_repo"], "fork/app")
                self.assertIn("repos/fork/app/git/ref/heads/main", self.calls)
                self.assertNotIn("upstream", self.calls)
        self.assertEqual(self.inspect((*target, "--repo", "org/app"), 0)["target_repo"], "org/app")
        self.assertEqual(self.inspect(("branch_ci", "--provider", "gitlab", *PROJECT), 0)["project"], "org/app")

    def test_origin_host_binds_every_github_request(self) -> None:
        failing = json.dumps(dict(total_count=1, workflow_runs=[workflow(7, "failure")]))
        password = secrets.token_hex(16)
        enterprise = "ghe.example.com"
        for origin, host, access in (
            ("ssh://git@ssh.github.com:443/fork/app.git", "github.com", {}),
            ("git@ssh.github.com:fork/app.git", "github.com", {}),
            ("https://github.com:443/fork/app.git", "github.com", {}),
            ("https://alice@github.com/fork/app.git", "github.com", {}),
            (f"https://alice:{password}@github.com/fork/app.git", "github.com", {}),
            ("ssh://git@github.com:22/fork/app.git", "github.com", {}),
            (f"git@{enterprise}:fork/app.git", enterprise, {"SIGNED_IN": enterprise}),
            ("https://GHE.example.com/fork/app", enterprise, {"GH_HOST": enterprise}),
        ):
            with self.subTest(origin=origin.replace(password, "PASSWORD")):
                result = self.execute(("branch_ci", "--provider", "github"), 1,
                                      ORIGIN=origin, RUNS=failing, **access)
                record = json.loads(result.stdout)
                self.assertEqual((record["target_repo"], record["verdict"]), ("fork/app", "failed"))
                self.assertNotIn(password, result.stdout + result.stderr + self.calls)
                requests = [line for line in self.calls.splitlines() if line.startswith(("gh api", "gh run"))]
                self.assertTrue(any(line.startswith("gh run") for line in requests))
                for request in requests:
                    self.assertRegex(request, rf"^gh (api --hostname {host} |run view 7 --repo {host}/fork/app )")

    def test_unverified_origin_stops_before_any_github_request(self) -> None:
        enterprise = "ghe.example.com"
        for origin, access in (
            ("git@github.com:fork/app.git\ngit@github.com:org/app.git", {}),
            ("git@github.com:fork/app.git", {"GH_HOST": enterprise}),
            (f"git@{enterprise}:fork/app.git", {}),
            (f"git@{enterprise}:fork/app.git", {"GH_HOST": "github.com", "SIGNED_IN": enterprise}),
            (f"git@{enterprise}:fork/app.git", {"SIGNED_IN": "other.example.com"}),
            ("https://github.com:8443/fork/app.git", {}),
            ("ssh://git@github.com:443/fork/app.git", {}),
            ("https://github.com.example.com/fork/app.git", {}),
            ("https://github.com@example.com/fork/app.git", {}),
            ("https://example.com#@github.com/fork/app.git", {}),
            ("https://ssh.github.com/fork/app.git", {}),
            ("https://github.com/group/fork/app.git", {}),
        ):
            with self.subTest(origin=origin, access=access):
                result = self.execute(("branch_ci", "--provider", "github"), 1, ORIGIN=origin, **access)
                self.assertEqual(json.loads(result.stderr)["error"], "repo_unresolved")
                self.assertNotRegex(self.calls, r"gh (api|run)")

    def test_branch_pins_are_expectations(self) -> None:
        for provider in (GITHUB, GITLAB):
            pinned = (*provider, "--head-sha", HEAD)
            for target in (provider, pinned):
                with self.subTest(target=target):
                    self.assertEqual(self.inspect(target, 0)["verdict"], "green")
                    moved = self.inspect(target, 2, AFTER=OTHER)
                    self.assertEqual(moved["verdict"], "unrelated")
                    self.assertEqual(moved["head_sha"], HEAD)
                    self.assertEqual(moved["observed_head_sha"], OTHER)
                    self.assertFalse(moved.get("existing_ci_fix_prs") or moved.get("existing_ci_fix_mrs"))
            mismatch = self.inspect(pinned, 2, BEFORE=OTHER)
            self.assertEqual(mismatch["verdict"], "unrelated")
            self.assertNotRegex(self.calls, r"/(actions/runs|pipelines)\?")

    def test_workflow_count_and_identity(self) -> None:
        for rows in ([workflow(7)], [workflow(7), workflow(7)], [workflow(7), None]):
            with self.subTest(rows=rows):
                result = self.inspect(GITHUB, 2, RUNS=json.dumps(dict(total_count=2, workflow_runs=rows)))
                self.assertEqual(result["verdict"], "missing")
        first = dict(total_count=101, workflow_runs=[workflow(i) for i in range(1, 101)])
        last = dict(total_count=101, workflow_runs=[workflow(101)])
        self.assertEqual(self.inspect(GITHUB, 0, RUNS=json.dumps(first), SECOND=json.dumps(last))["verdict"], "green")
        failing = dict(total_count=1, workflow_runs=[workflow(7, "failure")])
        self.assertEqual(self.inspect(GITHUB, 1, RUNS=json.dumps(failing))["verdict"], "failed")

    def test_gitlab_jobs_must_be_identifiable_and_complete(self) -> None:
        passing = dict(id=10, status="success")
        for invalid in (None, passing, {"status": "success"}, {"id": True, "status": "success"}):
            with self.subTest(invalid=invalid):
                record = self.inspect(GITLAB, 2, JOBS=json.dumps([passing, invalid]))
                self.assertEqual(record["verdict"], "missing")
        pages = json.dumps([passing]) + '\n[{"id":11,"status":"failed"}]'
        self.assertEqual(self.inspect(GITLAB, 1, JOBS=pages)["verdict"], "failed")

    def test_pr_verdict_and_transport_are_distinct(self) -> None:
        for checks, rc, verdict in (
            ([PASS], 0, "green"), ([], 0, "missing"),
            ([dict(PASS, state="IN_PROGRESS", bucket="pending")], 8, "running"),
            ([dict(PASS, state="SKIPPED", bucket="skipping")], 0, "skipped"),
            ([PASS, dict(name="docs", state="PENDING")], 0, "running"),
            ([PASS, None], 0, "unavailable"), ([PASS], 1, "unavailable"),
        ):
            with self.subTest(checks=checks, rc=rc):
                result = self.inspect(PR, 0 if verdict == "green" else 2,
                                      CHECKS=json.dumps(checks), EXIT=str(rc))
                self.assertEqual(result["verdict"], verdict)
        self.assertEqual(self.inspect(PR, 2, CHECKS="broken")["verdict"], "unavailable")
        self.assertEqual(self.inspect(PR, 2, AFTER=OTHER)["verdict"], "unrelated")
        self.assertEqual(self.inspect(PR, 0, NEGOTIATE="1")["verdict"], "green")
        self.assertEqual(self.inspect(PR, 2, ROLLUP='[{"context":"docs","state":"SUCCESS"}]')["verdict"], "unavailable")
        self.inspect(PR, 0, machine=False)

    def test_failure_evidence_stays_with_its_job(self) -> None:
        unit = dict(name="unit", state="FAILURE", link=f"{RUN}/job/10")
        lint = dict(name="lint", state="FAILURE", link=f"{RUN}/job/11")
        for rows in ([unit, lint], [lint, unit]):
            record = self.inspect(PR, 1, CHECKS=json.dumps(rows), EXIT="1")
            self.assertEqual(record["verdict"], "failed")
            logs = {r["name"]: r["logSnippet"] for r in record["results"]}
            self.assertIn("assertion failed", logs["unit"])
            self.assertIn("incorrect indent", logs["lint"])
            self.assertNotIn("incorrect indent", logs["unit"])
        for url in ("https://build.example/runs/7", RUN.replace("/org/", "/other/"),
                    RUN.replace("github.com", "other.example")):
            result = self.inspect(PR, 1, CHECKS=json.dumps([dict(unit, link=url)]))["results"][0]
            self.assertEqual(result["status"], "external")
            self.assertEqual(result["detailsUrl"], url)
            self.assertNotRegex(self.calls, r"gh run view|/actions/jobs/")
        stale = self.inspect(PR, 2, CHECKS=json.dumps([unit]), RUN_HEAD=OTHER)
        self.assertEqual(stale["verdict"], "unrelated")
        self.assertNotIn("/actions/jobs/", self.calls)
        for link in (RUN, f"{RUN}/job/99"):
            record = self.inspect(PR, 1, CHECKS=json.dumps([dict(unit, link=link)]))
            self.assertEqual(record["results"][0]["status"], "log_unavailable")
            self.assertNotIn("/actions/jobs/", self.calls)
        pending = self.inspect(PR, 1, CHECKS=json.dumps([unit]), TRACE="still in progress", TRACE_EXIT="1")
        self.assertEqual(pending["results"][0]["status"], "log_pending")
        record = self.inspect(PR, 1, CHECKS=json.dumps([unit]), TRACE="")
        self.assertEqual(record["results"][0]["status"], "log_unavailable")
        self.assertNotIn("logSnippet", record["results"][0])

    def test_mr_trace_availability(self) -> None:
        self.assertEqual(self.inspect(MR, 0)["verdict"], "green")
        for trace, code, state in (("", "0", "log_unavailable"),
                                   ("job is still running", "1", "log_pending"),
                                   ("unexpected value", "0", "ok")):
            result = self.inspect(MR, 1, JOBS='[{"id":10,"status":"failed"}]',
                                  TRACE=trace, TRACE_EXIT=code)["results"][0]
            self.assertEqual(result["log_status"], state)
            self.assertEqual("logSnippet" in result, state == "ok")


if __name__ == "__main__":
    unittest.main()
