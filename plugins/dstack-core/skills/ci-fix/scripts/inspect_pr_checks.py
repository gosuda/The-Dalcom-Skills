#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence
from urllib.parse import urlsplit

FAILED = {"fail", "failure", "error", "cancel", "cancelled", "canceled",
          "timed_out", "action_required", "startup_failure"}
RUNNING = {"in_progress", "pending", "queued", "requested", "waiting", "expected"}
SKIPPED = {"skipping", "skipped", "neutral", "stale"}
PR_URL = re.compile(r"https://([A-Za-z0-9.-]+(?::[0-9]+)?)/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/pull/([1-9][0-9]*)/?")
SUBPROCESS_TIMEOUT = 120

FAILURE_MARKERS = (
    "error",
    "fail",
    "failed",
    "traceback",
    "exception",
    "assert",
    "panic",
    "fatal",
    "timeout",
    "segmentation fault",
)

DEFAULT_MAX_LINES = 160
DEFAULT_CONTEXT_LINES = 30
PENDING_LOG_MARKERS = (
    "still in progress",
    "job is still running",
    "log will be available when it is complete",
)


class InspectionError(Exception):
    pass


@dataclass(frozen=True)
class PullRequest:
    host: str
    repo: str
    number: str
    head_sha: str

    @property
    def url(self) -> str:
        return f"https://{self.host}/{self.repo}/pull/{self.number}"


def run_gh_command(args: Sequence[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["gh", *args], cwd=cwd, text=True, capture_output=True, timeout=SUBPROCESS_TIMEOUT,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Inspect failing GitHub PR checks, fetch GitHub Actions logs, and extract a "
            "failure snippet."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--repo", default=".", help="Path inside the target Git repository."
    )
    parser.add_argument(
        "--pr", default=None, help="PR number or URL (defaults to current branch PR)."
    )
    parser.add_argument("--max-lines", type=int, default=DEFAULT_MAX_LINES)
    parser.add_argument("--context", type=int, default=DEFAULT_CONTEXT_LINES)
    parser.add_argument(
        "--json", action="store_true", help="Emit JSON instead of text output."
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    record: dict[str, Any] = {
        "pr": args.pr, "head_sha": None, "observed_head_sha": None,
        "verdict": "unavailable", "results": [],
    }
    try:
        root = find_git_root(Path(args.repo))
        if root is None:
            raise InspectionError("Not inside a Git repository.")
        auth = run_gh_command(["auth", "status"], root)
        if auth.returncode:
            raise InspectionError(auth.stderr.strip() or "gh authentication unavailable.")
        pr, _ = resolve_pr(args.pr, root)
        record.update(pr=pr.number, head_sha=pr.head_sha)
        checks = fetch_checks(pr.url, root)
        verdicts = [check_verdict(check) for check in checks]
        verdict = next(
            (state for state in ("failed", "running", "skipped", "unavailable") if state in verdicts),
            "green" if verdicts else "missing",
        )
        results = [
            analyze_check(check, pr, root, max(1, args.max_lines), max(1, args.context))
            if state == "failed" else {**check, "status": state}
            for check, state in zip(checks, verdicts)
        ]
        current, rollup = resolve_pr(pr.url, root, include_checks=verdict == "green")
        if current != pr or any(result.get("head_mismatch") for result in results):
            verdict = "unrelated"
        elif verdict == "green" and not confirms_green(rollup, checks):
            print("PR rollup does not confirm every passing check.", file=sys.stderr)
            verdict = "unavailable"
        record.update(observed_head_sha=current.head_sha, verdict=verdict, results=results)
    except (InspectionError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Error: {error}", file=sys.stderr)

    if args.json:
        print(json.dumps(record, indent=2))
    else:
        print(f"PR #{record['pr'] or '?'}: {record['verdict']}")
        if record["results"]:
            render_results(record["results"])
    return {"green": 0, "failed": 1}.get(record["verdict"], 2)


def find_git_root(start: Path) -> Path | None:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=start,
        timeout=SUBPROCESS_TIMEOUT,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def resolve_pr(
    value: str | None, root: Path, *, include_checks: bool = False,
) -> tuple[PullRequest, object]:
    if value is not None and not (re.fullmatch(r"[1-9][0-9]*", value) or PR_URL.fullmatch(value)):
        raise InspectionError("Expected a PR number or HTTPS pull request URL.")
    selector = [value] if value else []
    fields = "number,url,headRefOid" + (",statusCheckRollup" if include_checks else "")
    response = run_gh_command(["pr", "view", *selector, "--json", fields], root)
    if response.returncode:
        raise InspectionError(response.stderr.strip() or "Cannot read PR head.")
    data = json.loads(response.stdout)
    if not isinstance(data, dict):
        raise InspectionError("Invalid PR metadata.")
    match = PR_URL.fullmatch(str(data.get("url", "")))
    if not match or match[3] != str(data.get("number")):
        raise InspectionError("Missing or inconsistent PR identity.")
    if value and value.rstrip("/").lower() not in (match[3], match[0].rstrip("/").lower()):
        raise InspectionError("Unexpected PR identity.")
    sha = data.get("headRefOid")
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-fA-F]{40}(?:[0-9a-fA-F]{24})?", sha):
        raise InspectionError("Invalid PR head SHA.")
    return PullRequest(match[1], match[2], match[3], sha.lower()), data.get("statusCheckRollup")


def confirms_green(rollup: object, checks: list[dict[str, Any]]) -> bool:
    if not isinstance(rollup, list) or len(rollup) != len(checks):
        return False
    names: list[str] = []
    for entry in rollup:
        if not isinstance(entry, dict) or check_verdict(entry) != "green":
            return False
        name = entry.get("name") or entry.get("context")
        if not isinstance(name, str):
            return False
        names.append(name)
    return sorted(names) == sorted(check["name"] for check in checks)


def fetch_checks(url: str, root: Path) -> list[dict[str, Any]]:
    fields = ["name", "state", "bucket", "link", "startedAt", "completedAt", "workflow"]
    command = ["pr", "checks", url, "--json"]
    result = run_gh_command([*command, ",".join(fields)], root)
    if result.returncode:
        available = parse_available_fields(result.stderr or result.stdout)
        if available:
            selected = [key for key in fields + ["conclusion", "detailsUrl"] if key in available]
            if "name" not in selected or "state" not in selected:
                raise InspectionError("gh pr checks lacks name or state.")
            result = run_gh_command([*command, ",".join(selected)], root)
    if result.returncode not in (0, 1, 8) or (result.returncode and result.stderr.strip()):
        raise InspectionError(result.stderr.strip() or "Cannot read PR checks.")
    data = json.loads(result.stdout)
    if not isinstance(data, list) or any(
        not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip()
        for row in data
    ):
        raise InspectionError("Invalid PR check list.")
    if result.returncode:
        expected = "running" if result.returncode == 8 else "failed"
        if not any(check_verdict(row) == expected for row in data):
            raise InspectionError("gh exit status conflicts with check evidence.")
    return data


def check_verdict(check: dict[str, Any]) -> str:
    state = normalize_field(check.get("state") or check.get("status"))
    conclusion = normalize_field(check.get("conclusion"))
    bucket = normalize_field(check.get("bucket"))
    signals = {state, conclusion, bucket}
    if signals & FAILED:
        return "failed"
    if signals & RUNNING:
        return "running"
    if signals & SKIPPED:
        return "skipped"
    if bucket in ("", "pass") and (
        (state == "success" and conclusion in ("", "success"))
        or (state == "completed" and conclusion == "success")
    ):
        return "green"
    return "unavailable"


def analyze_check(
    check: dict[str, Any],
    pr: PullRequest,
    repo_root: Path,
    max_lines: int,
    context: int,
) -> dict[str, Any]:
    url = check.get("detailsUrl") or check.get("link") or ""
    base: dict[str, Any] = {
        "name": check["name"], "detailsUrl": url, "runId": None, "jobId": None,
    }
    try:
        parts = urlsplit(url if isinstance(url, str) else "")
    except ValueError:
        parts = urlsplit("")
    path = re.fullmatch(
        rf"/{re.escape(pr.repo)}/actions/runs/([1-9][0-9]*)(?:/job/([1-9][0-9]*))?/?",
        parts.path, re.IGNORECASE | re.ASCII,
    )
    if parts.scheme != "https" or parts.netloc.lower() != pr.host.lower() or not path:
        base.update(status="external", note="No Actions job in the target repository.")
        return base

    run_id, job_id = path.groups()
    base.update(runId=run_id, jobId=job_id)
    if not job_id:
        base.update(status="log_unavailable", error="The run link identifies no job.")
        return base
    try:
        metadata = fetch_run_metadata(run_id, pr, repo_root)
        if not metadata or not isinstance(metadata.get("headSha"), str):
            base.update(status="log_unavailable", error="Cannot verify the run head.")
            return base
        jobs = metadata.pop("jobs", None)
        base["run"] = metadata
        if metadata["headSha"].lower() != pr.head_sha:
            base.update(status="log_unavailable", head_mismatch=True, error="Run head differs from PR head.")
            return base
        if not isinstance(jobs, list) or not any(
            isinstance(job, dict) and str(job.get("databaseId")) == job_id for job in jobs
        ):
            base.update(status="log_unavailable", error="Cannot verify job membership in the run.")
            return base
        log_text, log_error = fetch_job_log(job_id, pr, repo_root)
    except (OSError, subprocess.TimeoutExpired, UnicodeDecodeError) as error:
        log_text, log_error = "", str(error)
    if is_log_pending_message(log_error):
        base.update(status="log_pending", note=log_error)
    elif log_error:
        base.update(status="log_unavailable", error=log_error)
    else:
        base.update(
            status="ok",
            logSnippet=extract_failure_snippet(log_text, max_lines=max_lines, context=context),
            logTail=tail_lines(log_text, max_lines),
        )
    return base


def fetch_run_metadata(run_id: str, pr: PullRequest, repo_root: Path) -> dict[str, Any] | None:
    fields = [
        "conclusion",
        "status",
        "workflowName",
        "name",
        "event",
        "headBranch",
        "headSha",
        "jobs",
        "url",
    ]
    result = run_gh_command(
        ["run", "view", run_id, "--json", ",".join(fields), "--repo", f"{pr.host}/{pr.repo}"], cwd=repo_root
    )
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    return data


def fetch_job_log(job_id: str, pr: PullRequest, repo_root: Path) -> tuple[str, str]:
    endpoint = f"/repos/{pr.repo}/actions/jobs/{job_id}/logs"
    result = subprocess.run(
        ["gh", "api", "--hostname", pr.host, endpoint],
        cwd=repo_root, capture_output=True, timeout=SUBPROCESS_TIMEOUT,
    )
    if result.returncode:
        message = (result.stderr or result.stdout).decode(errors="replace").strip()
        return "", message or "gh api job logs failed"
    if not result.stdout.strip():
        return "", result.stderr.decode(errors="replace").strip() or "Job log is empty."
    if is_zip_payload(result.stdout):
        return "", "Job logs returned a zip archive."
    return result.stdout.decode(errors="replace"), ""


def normalize_field(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().lower()


def parse_available_fields(message: str) -> list[str]:
    if "Available fields:" not in message:
        return []
    fields: list[str] = []
    collecting = False
    for line in message.splitlines():
        if "Available fields:" in line:
            collecting = True
            continue
        if not collecting:
            continue
        field = line.strip()
        if not field:
            continue
        fields.append(field)
    return fields


def is_log_pending_message(message: str) -> bool:
    lowered = message.lower()
    return any(marker in lowered for marker in PENDING_LOG_MARKERS)


def is_zip_payload(payload: bytes) -> bool:
    return payload.startswith(b"PK")


def extract_failure_snippet(log_text: str, max_lines: int, context: int) -> str:
    lines = log_text.splitlines()
    if not lines:
        return ""

    marker_index = find_failure_index(lines)
    if marker_index is None:
        return "\n".join(lines[-max_lines:])

    start = max(0, marker_index - context)
    end = min(len(lines), marker_index + context)
    window = lines[start:end]
    if len(window) > max_lines:
        window = window[-max_lines:]
    return "\n".join(window)


def find_failure_index(lines: Sequence[str]) -> int | None:
    for idx in range(len(lines) - 1, -1, -1):
        lowered = lines[idx].lower()
        if any(marker in lowered for marker in FAILURE_MARKERS):
            return idx
    return None


def tail_lines(text: str, max_lines: int) -> str:
    if max_lines <= 0:
        return ""
    lines = text.splitlines()
    return "\n".join(lines[-max_lines:])


def render_results(results: Iterable[dict[str, Any]]) -> None:
    for result in results:
        print("-" * 60)
        print(f"Check: {result.get('name', '')}")
        if result.get("detailsUrl"):
            print(f"Details: {result['detailsUrl']}")
        run_id = result.get("runId")
        if run_id:
            print(f"Run ID: {run_id}")
        job_id = result.get("jobId")
        if job_id:
            print(f"Job ID: {job_id}")
        status = result.get("status", "unknown")
        print(f"Status: {status}")

        run_meta = result.get("run", {})
        if run_meta:
            branch = run_meta.get("headBranch", "")
            sha = str(run_meta.get("headSha") or "")[:12]
            workflow = run_meta.get("workflowName") or run_meta.get("name") or ""
            conclusion = run_meta.get("conclusion") or run_meta.get("status") or ""
            print(f"Workflow: {workflow} ({conclusion})")
            if branch or sha:
                print(f"Branch/SHA: {branch} {sha}")
            if run_meta.get("url"):
                print(f"Run URL: {run_meta['url']}")

        if result.get("note"):
            print(f"Note: {result['note']}")

        if result.get("error"):
            print(f"Error fetching logs: {result['error']}")
            continue

        snippet = result.get("logSnippet") or ""
        if snippet:
            print("Failure snippet:")
            print(indent_block(snippet, prefix="  "))
        elif run_id:
            print("No snippet available.")
    print("-" * 60)


def indent_block(text: str, prefix: str = "  ") -> str:
    return "\n".join(f"{prefix}{line}" for line in text.splitlines())


if __name__ == "__main__":
    raise SystemExit(main())
