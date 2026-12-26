#!/usr/bin/env python3
"""Inspect PR checks.

JSON contract: one object with pr/headSha/verdict/note/error/results on
stdout for every --json exit path and diagnostics on stderr.  The object
has fields ``pr``, ``headSha``, ``verdict``, ``note``, ``error``, and
``results``.  ``results`` holds existing failure analyses when verdict is
failed and one summary per check otherwise.

Exit mapping: green 0 (resolved stable head plus complete passing set
only), failed 1, unavailable 1 (transport/parse/auth/repo errors, see
error field), running/skipped/missing 2 (indeterminate, keep watching,
never green).

Absence of failing checks is not success: green requires a resolved
stable head plus a complete passing set only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence
from urllib.parse import urlsplit

FAILURE_CONCLUSIONS = {
    "failure",
    "cancelled",
    "timed_out",
    "action_required",
}

FAILURE_STATES = {
    "failure",
    "error",
    "cancelled",
    "timed_out",
    "action_required",
}

FAILURE_BUCKETS = {"fail"}

BUCKET_CATEGORIES = {
    "pass": "passing",
    "pending": "pending",
    "skipping": "skipped",
    "skipped": "skipped",
    "skip": "skipped",
}

CONCLUSION_CATEGORIES = {
    "success": "passing",
    "skipped": "skipped",
    "neutral": "skipped",
}

STATE_CATEGORIES = {
    "success": "passing",
    "pending": "pending",
    "queued": "pending",
    "in_progress": "pending",
    "waiting": "pending",
    "requested": "pending",
    "expected": "pending",
    "skipped": "skipped",
}

VERDICT_EXIT_CODES = {
    "green": 0,
    "failed": 1,
    "unavailable": 1,
    "running": 2,
    "skipped": 2,
    "missing": 2,
}

HEAD_SHA_RE = re.compile(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")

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
    "log will be available when it is complete",
)
ACTIONS_RUN_PATH_RE = re.compile(
    r"^/([^/]+)/([^/]+)/actions/runs/(\d+)(?:/attempts/\d+)?(?:/jobs?/(\d+))?/?$"
)


class GhResult:
    def __init__(self, returncode: int, stdout: str, stderr: str):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def run_gh_command(args: Sequence[str], cwd: Path) -> GhResult:
    process = subprocess.run(
        ["gh", *args],
        cwd=cwd,
        text=True,
        capture_output=True,
    )
    return GhResult(process.returncode, process.stdout, process.stderr)


def run_gh_command_raw(args: Sequence[str], cwd: Path) -> tuple[int, bytes, str]:
    process = subprocess.run(
        ["gh", *args],
        cwd=cwd,
        capture_output=True,
    )
    stderr = process.stderr.decode(errors="replace")
    return process.returncode, process.stdout, stderr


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
        "pr": args.pr,
        "headSha": "",
        "verdict": "unavailable",
        "note": "",
        "error": "",
        "results": [],
    }

    def unavailable(message: str) -> int:
        record["error"] = message
        print(message, file=sys.stderr)
        if args.json:
            print(json.dumps(record, indent=2))
        return 1

    repo_root = find_git_root(Path(args.repo))
    if repo_root is None:
        return unavailable("Error: not inside a Git repository.")

    auth_error = ensure_gh_available(repo_root)
    if auth_error:
        return unavailable(auth_error)

    pr_value, pr_error = resolve_pr(args.pr, repo_root)
    if pr_value is None:
        return unavailable(pr_error)
    record["pr"] = pr_value

    head_sha, head_error = fetch_head_sha(pr_value, repo_root)
    record["headSha"] = head_sha or ""

    checks, checks_error = fetch_checks(pr_value, repo_root)
    if checks is None:
        return unavailable(checks_error)

    classifications = [classify_check(check) for check in checks]
    failing = [
        check
        for check, classification in zip(checks, classifications)
        if classification == "failing"
    ]

    if failing:
        repo_binding = fetch_repo_binding(repo_root)
        repo_host, repo_slug = repo_binding if repo_binding is not None else ("", "")

        results = []
        for check in failing:
            results.append(
                analyze_check(
                    check,
                    repo_root=repo_root,
                    max_lines=max(1, args.max_lines),
                    context=max(1, args.context),
                    repo_host=repo_host,
                    repo_slug=repo_slug,
                )
            )
        record["results"] = results
    else:
        record["results"] = [summarize_check(check) for check in checks]

    head_note = ""
    if head_error:
        head_note = (
            f"PR head SHA unresolved ({head_error}); "
            "checks cannot be bound to a head."
        )
    elif head_sha:
        confirm_sha, confirm_error = fetch_head_sha(pr_value, repo_root)
        if confirm_error:
            head_note = (
                f"PR head SHA could not be re-resolved ({confirm_error}); "
                "checks cannot be bound to a stable head."
            )
        elif confirm_sha != head_sha:
            head_note = "PR head moved during inspection; re-inspect the new head."

    verdict, note = verdict_for(classifications, head_note)
    record["verdict"] = verdict
    record["note"] = note

    if args.json:
        print(json.dumps(record, indent=2))
    else:
        render_record(record)

    return VERDICT_EXIT_CODES[verdict]


def find_git_root(start: Path) -> Path | None:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=start,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def ensure_gh_available(repo_root: Path) -> str:
    result = run_gh_command(["auth", "status"], cwd=repo_root)
    if result.returncode == 0:
        return ""
    message = (result.stderr or result.stdout or "").strip()
    return message or "Error: gh not authenticated."


def resolve_pr(pr_value: str | None, repo_root: Path) -> tuple[str | None, str]:
    if pr_value:
        return (pr_value, "")
    result = run_gh_command(["pr", "view", "--json", "number"], cwd=repo_root)
    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        return (None, message or "Error: unable to resolve PR.")
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return (None, "Error: unable to parse PR JSON.")
    number = data.get("number")
    if not number:
        return (None, "Error: no PR number found.")
    return (str(number), "")


def fetch_checks(pr_value: str, repo_root: Path) -> tuple[list[dict[str, Any]] | None, str]:
    primary_fields = [
        "name",
        "state",
        "conclusion",
        "detailsUrl",
        "startedAt",
        "completedAt",
    ]
    result = run_gh_command(
        ["pr", "checks", pr_value, "--json", ",".join(primary_fields)],
        cwd=repo_root,
    )
    if result.returncode != 0:
        message = "\n".join(filter(None, [result.stderr, result.stdout])).strip()
        available_fields = parse_available_fields(message)
        if available_fields:
            fallback_fields = [
                "name",
                "state",
                "bucket",
                "link",
                "startedAt",
                "completedAt",
                "workflow",
            ]
            selected_fields = [
                field for field in fallback_fields if field in available_fields
            ]
            if not selected_fields:
                return None, "Error: no usable fields available for gh pr checks."
            result = run_gh_command(
                ["pr", "checks", pr_value, "--json", ",".join(selected_fields)],
                cwd=repo_root,
            )
            if result.returncode != 0:
                message = (result.stderr or result.stdout or "").strip()
                return None, message or "Error: gh pr checks failed."
        else:
            return None, message or "Error: gh pr checks failed."
    try:
        data = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return None, "Error: unable to parse checks JSON."
    if not isinstance(data, list):
        return None, "Error: unexpected checks JSON shape."
    return data, ""


def is_failing(check: dict[str, Any]) -> bool:
    conclusion = normalize_field(check.get("conclusion"))
    if conclusion in FAILURE_CONCLUSIONS:
        return True
    state = normalize_field(check.get("state") or check.get("status"))
    if state in FAILURE_STATES:
        return True
    bucket = normalize_field(check.get("bucket"))
    return bucket in FAILURE_BUCKETS


def classify_check(check: object) -> str:
    if not isinstance(check, dict):
        return "unknown"
    if not normalize_field(check.get("name")):
        return "unknown"
    if is_failing(check):
        return "failing"
    bucket = normalize_field(check.get("bucket"))
    conclusion = normalize_field(check.get("conclusion"))
    state = normalize_field(check.get("state"))
    status = normalize_field(check.get("status"))
    categories: set[str] = set()
    bucket_category = BUCKET_CATEGORIES.get(bucket)
    if bucket_category is not None:
        categories.add(bucket_category)
    conclusion_category = CONCLUSION_CATEGORIES.get(conclusion)
    if conclusion_category is not None:
        categories.add(conclusion_category)
    state_category = STATE_CATEGORIES.get(state or status)
    if state_category is not None:
        categories.add(state_category)
    if len(categories) == 1:
        return next(iter(categories))
    return "unknown"


def summarize_check(check: object) -> dict[str, Any]:
    data: dict[str, Any] = check if isinstance(check, dict) else {}
    return {
        "name": data.get("name", ""),
        "classification": classify_check(check),
        "state": data.get("state") or data.get("status") or "",
        "conclusion": data.get("conclusion") or "",
        "bucket": data.get("bucket") or "",
        "detailsUrl": data.get("detailsUrl") or data.get("link") or "",
    }


def fetch_head_sha(pr_value: str, repo_root: Path) -> tuple[str, str]:
    result = run_gh_command(
        ["pr", "view", pr_value, "--json", "headRefOid"],
        cwd=repo_root,
    )
    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        return ("", message or "Error: gh pr view failed.")
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return ("", "Error: unable to parse PR head JSON.")
    if not isinstance(data, dict):
        return ("", "Error: unexpected PR head JSON shape.")
    sha = str(data.get("headRefOid") or data.get("headSha") or "").strip().lower()
    if not HEAD_SHA_RE.match(sha):
        return ("", "Error: PR head SHA is missing or malformed.")
    return (sha, "")


def verdict_for(classifications: Sequence[str], head_note: str) -> tuple[str, str]:
    if head_note:
        return ("missing", head_note)
    if "failing" in classifications:
        return ("failed", "")
    if not classifications:
        return ("missing", "PR returned no checks; no CI is proven, never green.")
    if "pending" in classifications:
        return (
            "running",
            "Checks are still running; incomplete checks are not diagnosed, never green.",
        )
    if "skipped" in classifications:
        return (
            "skipped",
            "Checks were skipped or neutral; a skipped set is not a pass, never green.",
        )
    if "unknown" in classifications:
        return (
            "missing",
            "Some checks carry no usable pass evidence; a complete passing set is not proven, never green.",
        )
    return ("green", "")


def analyze_check(
    check: dict[str, Any],
    repo_root: Path,
    max_lines: int,
    context: int,
    *,
    repo_host: str | None = None,
    repo_slug: str | None = None,
) -> dict[str, Any]:
    if repo_host is None and repo_slug is None:
        binding = fetch_repo_binding(repo_root)
        repo_host, repo_slug = binding if binding is not None else ("", "")

    url = check.get("detailsUrl") or check.get("link") or ""
    run_id, job_id = parse_actions_url(url, repo_host, repo_slug)
    check_name = check.get("name", "")
    base: dict[str, Any] = {
        "name": check_name,
        "detailsUrl": url,
        "runId": run_id,
        "jobId": job_id,
    }

    if run_id is None:
        base["status"] = "external"
        if not repo_slug or not repo_host:
            base["note"] = (
                "Unable to bind repository host/slug; refusing local Actions log lookup."
            )
        else:
            base["note"] = (
                "No GitHub Actions run id detected for the bound repository in detailsUrl."
            )
        return base

    metadata = fetch_run_metadata(run_id, repo_root)
    log_text, log_error, log_status = fetch_check_log(
        run_id=run_id,
        job_id=job_id,
        repo_root=repo_root,
        check_name=check_name,
        repo_host=repo_host,
        repo_slug=repo_slug,
    )

    if log_status == "pending":
        base["status"] = "log_pending"
        base["note"] = log_error or "Logs are not available yet."
        if metadata:
            base["run"] = metadata
        return base

    if log_status != "ok" or log_error:
        base["status"] = "log_unavailable"
        base["error"] = log_error or "Logs are unavailable."
        if metadata:
            base["run"] = metadata
        return base

    if not log_text.strip():
        base["status"] = "log_unavailable"
        base["note"] = "Job log is empty."
        if metadata:
            base["run"] = metadata
        return base

    snippet = extract_failure_snippet(log_text, max_lines=max_lines, context=context)
    base["status"] = "ok"
    base["run"] = metadata or {}
    base["logSnippet"] = snippet
    base["logTail"] = tail_lines(log_text, max_lines)
    return base


def parse_actions_url(
    url: str,
    expected_host: str | None,
    expected_repo: str | None,
) -> tuple[str | None, str | None]:
    if not url or not expected_host or not expected_repo:
        return None, None
    parsed = urlsplit(url.strip())
    if parsed.scheme not in ("https", "http"):
        return None, None
    if parsed.username is not None or parsed.password is not None:
        return None, None
    if not parsed.hostname or parsed.hostname.lower() != expected_host.lower():
        return None, None
    match = ACTIONS_RUN_PATH_RE.match(parsed.path)
    if not match:
        return None, None
    owner, repo, run_id, job_id = match.groups()
    if f"{owner}/{repo}".lower() != expected_repo.lower():
        return None, None
    return run_id, job_id


def extract_run_id(
    url: str,
    expected_host: str | None = None,
    expected_repo: str | None = None,
) -> str | None:
    run_id, _ = parse_actions_url(url, expected_host, expected_repo)
    return run_id


def extract_job_id(
    url: str,
    expected_host: str | None = None,
    expected_repo: str | None = None,
) -> str | None:
    _, job_id = parse_actions_url(url, expected_host, expected_repo)
    return job_id


def fetch_run_metadata(run_id: str, repo_root: Path) -> dict[str, Any] | None:
    fields = [
        "conclusion",
        "status",
        "workflowName",
        "name",
        "event",
        "headBranch",
        "headSha",
        "url",
    ]
    result = run_gh_command(
        ["run", "view", run_id, "--json", ",".join(fields)], cwd=repo_root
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


def filter_run_log_for_job(run_log: str, job_name: str) -> str:
    """Extract lines from a `gh run view --log` output matching job_name exactly."""
    if not run_log or not job_name:
        return ""
    target = job_name.strip()
    if not target:
        return ""
    matched: list[str] = []
    for line in run_log.splitlines():
        if "\t" not in line:
            continue
        prefix = line.split("\t", 1)[0].strip()
        if prefix == target:
            matched.append(line)
    return "\n".join(matched)


def fetch_check_log(
    run_id: str,
    job_id: str | None,
    repo_root: Path,
    *,
    check_name: str = "",
    repo_host: str | None = None,
    repo_slug: str | None = None,
) -> tuple[str, str, str]:
    if job_id:
        job_log, job_error = fetch_run_job_log(run_id, job_id, repo_root)
        if not job_error and job_log.strip():
            return job_log, "", "ok"

        api_log, api_error = fetch_job_log(
            job_id, repo_root, repo_host=repo_host, repo_slug=repo_slug
        )
        if not api_error and api_log.strip():
            return api_log, "", "ok"

        for err in (api_error, job_error):
            if err and is_log_pending_message(err):
                return "", err, "pending"
        if api_error:
            return "", api_error, "unavailable"
        if job_error:
            return "", job_error, "unavailable"
        return "", "Job log is empty.", "unavailable"

    log_text, log_error = fetch_run_log(run_id, repo_root)
    if log_error:
        if is_log_pending_message(log_error):
            return "", log_error, "pending"
        return "", log_error, "unavailable"
    if not log_text.strip():
        return "", "Run log is empty.", "unavailable"
    attributed = filter_run_log_for_job(log_text, check_name)
    if not attributed:
        return (
            "",
            f"Run log could not be attributed to check '{check_name}'.",
            "unavailable",
        )
    return attributed, "", "ok"


def fetch_run_job_log(
    run_id: str,
    job_id: str,
    repo_root: Path,
) -> tuple[str, str]:
    result = run_gh_command(
        ["run", "view", run_id, "--log", "--job", job_id], cwd=repo_root
    )
    if result.returncode != 0:
        error = (result.stderr or result.stdout or "").strip()
        return "", error or "gh run view --job failed"
    return result.stdout, ""


def fetch_run_log(run_id: str, repo_root: Path) -> tuple[str, str]:
    result = run_gh_command(["run", "view", run_id, "--log"], cwd=repo_root)
    if result.returncode != 0:
        error = (result.stderr or result.stdout or "").strip()
        return "", error or "gh run view failed"
    return result.stdout, ""


def fetch_job_log(
    job_id: str,
    repo_root: Path,
    *,
    repo_host: str | None = None,
    repo_slug: str | None = None,
) -> tuple[str, str]:
    if not repo_slug:
        repo_slug = fetch_repo_slug(repo_root)
    if not repo_slug:
        return "", "Error: unable to resolve repository name for job logs."
    endpoint = f"/repos/{repo_slug}/actions/jobs/{job_id}/logs"
    args = ["api"]
    if repo_host:
        args.extend(["--hostname", repo_host])
    args.append(endpoint)
    returncode, stdout_bytes, stderr = run_gh_command_raw(args, cwd=repo_root)
    if returncode != 0:
        message = (stderr or stdout_bytes.decode(errors="replace")).strip()
        return "", message or "gh api job logs failed"
    if is_zip_payload(stdout_bytes):
        return "", "Job logs returned a zip archive; unable to parse."
    return stdout_bytes.decode(errors="replace"), ""


def fetch_repo_binding(repo_root: Path) -> tuple[str, str] | None:
    """Resolve (host, owner/repo) for the bound GitHub repository."""
    result = run_gh_command(
        ["repo", "view", "--json", "nameWithOwner,url"], cwd=repo_root
    )
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    name_with_owner = data.get("nameWithOwner")
    if not isinstance(name_with_owner, str) or not name_with_owner.strip():
        return None
    repo_slug = name_with_owner.strip()
    if "/" not in repo_slug:
        return None
    host = ""
    raw_url = data.get("url")
    if isinstance(raw_url, str) and raw_url.strip():
        parsed = urlsplit(raw_url.strip())
        if parsed.hostname:
            host = parsed.hostname.lower()
    if not host:
        host = (os.environ.get("GH_HOST") or "github.com").strip().lower()
    return host, repo_slug


def fetch_repo_slug(repo_root: Path) -> str | None:
    binding = fetch_repo_binding(repo_root)
    if binding is None:
        return None
    return binding[1]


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
            remainder = line.split("Available fields:", 1)[1]
            fields.extend(
                token
                for token in re.split(r"[,\s]+", remainder.strip())
                if token
            )
            continue
        if not collecting:
            continue
        field = line.strip()
        if not field:
            continue
        fields.extend(token for token in re.split(r"[,\s]+", field) if token)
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


def render_results(pr_number: str, results: Iterable[dict[str, Any]]) -> None:
    results_list = list(results)
    print(f"PR #{pr_number}: {len(results_list)} failing checks analyzed.")
    for result in results_list:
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
            sha = (run_meta.get("headSha") or "")[:12]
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
        else:
            print("No snippet available.")
    print("-" * 60)


def render_record(record: dict[str, Any]) -> None:
    verdict = record.get("verdict", "")
    pr = record.get("pr")
    if verdict == "failed":
        if record.get("note"):
            print(f"Note: {record['note']}")
        render_results(str(pr), record.get("results") or [])
        return
    if verdict == "green":
        print(f"PR #{pr}: no failing checks detected.")
        return
    if verdict == "unavailable":
        return
    print(f"PR #{pr}: verdict {verdict}.")
    if record.get("note"):
        print(f"Note: {record['note']}")
    for result in record.get("results") or []:
        if not isinstance(result, dict):
            continue
        name = result.get("name") or "<unnamed>"
        classification = result.get("classification") or "unknown"
        print(f"- {name}: {classification}")
    print("-" * 60)


def indent_block(text: str, prefix: str = "  ") -> str:
    return "\n".join(f"{prefix}{line}" for line in text.splitlines())


if __name__ == "__main__":
    raise SystemExit(main())
