#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from dataclasses import dataclass
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

DEFAULT_TIMEOUT_S = 60.0
GITHUB_PAGE_SIZE = 50
GITLAB_PER_PAGE = 100
CI_BOT_LOGINS = frozenset({"codecov"})

GITHUB_LIST_QUERY = """
query ListPRs(
  $owner: String!,
  $repo: String!,
  $state: PullRequestState!,
  $base: String,
  $first: Int!,
  $endCursor: String
) {
  repository(owner: $owner, name: $repo) {
    pullRequests(
      states: [$state],
      baseRefName: $base,
      first: $first,
      orderBy: {field: UPDATED_AT, direction: DESC},
      after: $endCursor
    ) {
      nodes {
        number
        title
        url
        state
        isDraft
        mergeable
        baseRefName
        baseRefOid
        headRefName
        headRefOid
        isCrossRepository
        maintainerCanModify
        updatedAt
        mergedAt
        mergeCommit { oid }
        author { login }
        baseRepository { nameWithOwner }
        headRepository { nameWithOwner }
        reviewThreads(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes { isResolved }
        }
        comments(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes {
            author { login }
            body
            createdAt
          }
        }
        reviews(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes {
            author { login }
            body
            state
            submittedAt
          }
        }
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
}
"""

GITHUB_OPEN_FOLLOWUPS_QUERY = """
query OpenFollowups($owner: String!, $repo: String!, $endCursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequests(
      states: [OPEN],
      first: 50,
      orderBy: {field: UPDATED_AT, direction: DESC},
      after: $endCursor
    ) {
      nodes {
        number
        title
        url
        headRefName
        baseRefName
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
}
"""


class HelperError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details if isinstance(details, dict) else {}


def emit_error(err: HelperError, context: dict | None = None) -> None:
    payload: dict = {"error": err.code, "message": err.message}
    if context:
        payload.update(context)
    payload.update(err.details)
    print(json.dumps(payload, indent=2, sort_keys=True), file=sys.stderr)


def check_repo(raw: str | None) -> str:
    repo = (raw or "").strip()
    if not repo or "://" in repo or any(ch.isspace() for ch in repo):
        raise HelperError("usage", f"repository must look like OWNER/REPO: {raw!r}")
    parts = repo.split("/")
    if len(parts) != 2 or not all(parts):
        raise HelperError("usage", f"repository must look like OWNER/REPO: {raw!r}")
    for segment in parts:
        if not all(ch.isalnum() or ch in "._-" for ch in segment):
            raise HelperError("usage", f"repository segment has an illegal character: {segment!r}")
    return repo


def check_host(raw: str | None) -> str:
    host = (raw or "").strip()
    if not host:
        raise HelperError("usage", "host must not be empty")
    if "://" in host or "/" in host or "@" in host or any(ch.isspace() for ch in host):
        raise HelperError("usage", f"host must be a bare hostname, not a URL or path: {raw!r}")
    return host


def check_project(raw: str | None) -> str:
    project = (raw or "").strip()
    if not project or "/" not in project or project.startswith("/") or project.endswith("/"):
        raise HelperError("usage", f"project must look like GROUP/PROJECT: {raw!r}")
    for segment in project.split("/"):
        if not segment or not all(ch.isalnum() or ch in "._-" for ch in segment):
            raise HelperError("usage", f"project segment is invalid in {raw!r}: {segment!r}")
    return project


def check_limit(raw: object) -> int:
    if raw is None:
        return 0
    if type(raw) is bool:
        raise HelperError("usage", f"limit must be a non-negative integer: {raw!r}")
    try:
        limit = int(raw)
    except (TypeError, ValueError) as err:
        raise HelperError("usage", f"limit must be a non-negative integer: {raw!r}") from err
    if limit < 0:
        raise HelperError("usage", f"limit must be >= 0: {raw!r}")
    return limit


def parse_iso_timestamp(raw: object, field_name: str = "timestamp", error_code: str = "usage") -> datetime:
    if not isinstance(raw, str) or not raw.strip():
        raise HelperError(error_code, f"{field_name} must be a non-empty ISO-8601 string: {raw!r}")
    text = raw.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as err:
        raise HelperError(error_code, f"invalid ISO-8601 {field_name}: {raw!r}") from err
    if dt.tzinfo is None:
        raise HelperError(error_code, f"{field_name} must include timezone offset or Z: {raw!r}")
    return dt.astimezone(timezone.utc)


def check_since(raw: str | None) -> tuple[str | None, datetime | None]:
    if raw is None:
        return None, None
    dt = parse_iso_timestamp(raw, "since")
    return dt.isoformat(), dt


def check_optional_filter(raw: str | None, name: str) -> str | None:
    if raw is None:
        return None
    val = raw.strip()
    if not val:
        raise HelperError("usage", f"--{name} must not be empty when specified")
    return val


def check_include_all_open(include_all_open: bool, state: str) -> bool:
    if include_all_open and state != "open":
        raise HelperError("usage", "--include-all-open is only valid with --state open")
    return bool(include_all_open)


def check_sandbox_and_forks(sandboxed: bool, include_forks: bool, state: str) -> tuple[bool, bool]:
    if sandboxed and state != "open":
        raise HelperError("usage", "--sandboxed is only valid with --state open")
    if include_forks and state != "open":
        raise HelperError("usage", "--include-forks is only valid with --state open")
    if include_forks and not sandboxed:
        raise HelperError("usage", "--include-forks requires --sandboxed")
    return bool(sandboxed), bool(include_forks)


def _optional_head_sha(raw: object) -> str | None:
    if type(raw) is bool or not isinstance(raw, str):
        return None
    sha = raw.strip()
    if len(sha) not in (40, 64) or not all(ch in "0123456789abcdefABCDEF" for ch in sha):
        return None
    return sha.lower()


def parse_trusted_heads(raw_values: list[str] | None, state: str) -> dict[int, str]:
    if raw_values and state != "open":
        raise HelperError("usage", "--trust-head is only valid with --state open")
    trusted: dict[int, str] = {}
    for raw in raw_values or []:
        entry = (raw or "").strip()
        if ":" not in entry:
            raise HelperError("usage", f"--trust-head must use ID:FULL_HEX_SHA format: {raw!r}")
        id_part, sha_part = entry.split(":", 1)
        id_clean = id_part.strip()
        if not id_clean.isdigit():
            raise HelperError("usage", f"--trust-head ID must be a positive integer: {raw!r}")
        item_id = int(id_clean)
        if item_id <= 0:
            raise HelperError("usage", f"--trust-head ID must be a positive integer: {raw!r}")
        sha = _optional_head_sha(sha_part)
        if sha is None:
            raise HelperError("usage", f"--trust-head SHA must be a full 40- or 64-character hex string: {raw!r}")
        if item_id in trusted and trusted[item_id] != sha:
            raise HelperError("usage", f"conflicting --trust-head SHAs provided for ID {item_id}")
        trusted[item_id] = sha
    return trusted


def _item_head_sha(item: dict) -> str | None:
    return _optional_head_sha(item.get("head_oid")) or _optional_head_sha(item.get("head_sha"))


def check_timeout(raw: object) -> float:
    if type(raw) is bool:
        raise HelperError("usage", f"timeout must be a positive number of seconds: {raw!r}")
    try:
        timeout_s = float(raw)
    except (TypeError, ValueError) as err:
        raise HelperError("usage", f"timeout must be a positive number of seconds: {raw!r}") from err
    if not math.isfinite(timeout_s) or timeout_s <= 0:
        raise HelperError("usage", f"timeout must be a positive finite number of seconds: {raw!r}")
    return timeout_s


def _run(argv: list[str], timeout_s: float, label: str, input_text: str | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            argv,
            input=input_text,
            stdin=subprocess.DEVNULL if input_text is None else None,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as err:
        raise HelperError("timeout", f"command timed out after {timeout_s:g}s: {label}", {"endpoint": label}) from err
    except UnicodeDecodeError as err:
        raise HelperError("subprocess_failed", f"output not UTF-8 for {label}", {"endpoint": label}) from err
    except OSError as err:
        raise HelperError("subprocess_failed", f"failed to run {argv[0]} for {label}: {err}", {"endpoint": label}) from err


def _run_json(argv: list[str], timeout_s: float, label: str, input_text: str | None = None) -> object:
    proc = _run(argv, timeout_s, label, input_text=input_text)
    if proc.returncode != 0:
        raise HelperError(
            "subprocess_failed",
            f"command failed (exit {proc.returncode}): {label}",
            {"endpoint": label, "exit": proc.returncode, "stderr": (proc.stderr or "")[:2000]},
        )
    if not (proc.stdout or "").strip():
        raise HelperError("malformed_payload", f"empty output from {label}", {"endpoint": label})
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as err:
        raise HelperError("malformed_payload", f"invalid JSON from {label}: {err}", {"endpoint": label}) from err


def resolve_github_repo(explicit_repo: str | None, timeout_s: float) -> str:
    if explicit_repo is not None:
        return check_repo(explicit_repo)
    proc = _run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"], timeout_s, "gh repo view")
    if proc.returncode != 0 or not (proc.stdout or "").strip():
        raise HelperError(
            "repo_unresolved",
            "could not resolve GitHub OWNER/REPO from current directory; pass --repo OWNER/REPO",
            {"stderr": (proc.stderr or "")[:1000]},
        )
    return check_repo(proc.stdout.strip())


def _github_graphql(query: str, variables: dict, timeout_s: float, label: str) -> dict:
    body = json.dumps({"query": query, "variables": variables})
    payload = _run_json(["gh", "api", "graphql", "--input", "-"], timeout_s, label, input_text=body)
    if not isinstance(payload, dict):
        raise HelperError("malformed_payload", f"expected JSON object from {label}", {"endpoint": label})
    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        raise HelperError("graphql_error", f"GraphQL errors from {label}", {"endpoint": label, "errors": errors[:5]})
    data = payload.get("data")
    if not isinstance(data, dict):
        raise HelperError("malformed_payload", f"missing data object from {label}", {"endpoint": label})
    return data


def _conn_truncated(conn: dict, nodes: list) -> bool:
    page_info = conn.get("pageInfo") or {}
    if page_info.get("hasNextPage") is True:
        return True
    total = conn.get("totalCount")
    if type(total) is int and total > len(nodes):
        return True
    return False


def _is_non_author_actionable_entry(entry: dict, pr_author_login: str | None, state: str, merged_at: datetime | None, time_key: str) -> bool:
    if not isinstance(entry, dict):
        return False
    body = entry.get("body")
    if not isinstance(body, str) or not body.strip():
        return False
    author_obj = entry.get("author")
    actor = author_obj.get("login") if isinstance(author_obj, dict) else None
    if isinstance(actor, str):
        actor_lower = actor.lower()
        if actor_lower in CI_BOT_LOGINS:
            return False
        if pr_author_login is not None and actor_lower == pr_author_login.lower():
            return False
    if state == "merged" and merged_at is not None:
        ts_raw = entry.get(time_key)
        if not isinstance(ts_raw, str) or not ts_raw.strip():
            return True
        try:
            entry_dt = parse_iso_timestamp(ts_raw, time_key)
        except HelperError:
            return True
        return entry_dt >= merged_at
    return True


def classify_github_actionable(node: dict, state: str) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    pr_author_obj = node.get("author")
    pr_author_login = pr_author_obj.get("login") if isinstance(pr_author_obj, dict) else None
    merged_at: datetime | None = None
    if state == "merged" and isinstance(node.get("mergedAt"), str) and node["mergedAt"].strip():
        try:
            merged_at = parse_iso_timestamp(node["mergedAt"], "mergedAt")
        except HelperError:
            merged_at = None

    threads_conn = node.get("reviewThreads") or {}
    thread_nodes = threads_conn.get("nodes") or []
    if any(isinstance(t, dict) and t.get("isResolved") is False for t in thread_nodes):
        reasons.append("unresolved_threads")
    elif _conn_truncated(threads_conn, thread_nodes):
        reasons.append("truncated_review_threads")

    comments_conn = node.get("comments") or {}
    comment_nodes = comments_conn.get("nodes") or []
    if any(_is_non_author_actionable_entry(c, pr_author_login, state, merged_at, "createdAt") for c in comment_nodes):
        reasons.append("post_merge_comments" if state == "merged" else "top_level_comments")
    elif _conn_truncated(comments_conn, comment_nodes):
        reasons.append("truncated_comments")

    reviews_conn = node.get("reviews") or {}
    review_nodes = reviews_conn.get("nodes") or []
    if any(_is_non_author_actionable_entry(r, pr_author_login, state, merged_at, "submittedAt") for r in review_nodes):
        reasons.append("post_merge_reviews" if state == "merged" else "review_bodies")
    elif _conn_truncated(reviews_conn, review_nodes):
        reasons.append("truncated_reviews")

    if state == "open" and node.get("mergeable") == "CONFLICTING":
        reasons.append("merge_conflicts")

    return len(reasons) > 0, reasons


def classify_gitlab_actionable(mr: dict, state: str = "open") -> tuple[bool, list[str]]:
    reasons: list[str] = []
    blocking_resolved = mr.get("blocking_discussions_resolved")
    if blocking_resolved is False:
        reasons.append("unresolved_discussions")
    user_notes = mr.get("user_notes_count")
    if type(user_notes) is int and user_notes > 0:
        reasons.append("notes_present")
    if state == "open" and (mr.get("detailed_merge_status") == "conflict" or mr.get("has_conflicts") is True):
        reasons.append("merge_conflicts")
    if blocking_resolved is None and user_notes is None:
        reasons.append("incomplete_metadata")
    return len(reasons) > 0, reasons


def match_existing_followups(target_id: int, open_items: list[dict], provider: str) -> list[dict]:
    if provider == "github":
        branch_re = re.compile(rf"^followup/pr-{target_id}(?:-|$)")
        title_re = re.compile(rf"follow-?up.*#{target_id}(?!\d)", re.IGNORECASE)
        branch_key = "head_ref"
    else:
        branch_re = re.compile(rf"^followup/mr-{target_id}(?:-|$)")
        title_re = re.compile(rf"follow-?up.*!{target_id}(?!\d)", re.IGNORECASE)
        branch_key = "head_ref"

    hits: list[dict] = []
    for item in open_items:
        branch = item.get(branch_key) or ""
        title = item.get("title") or ""
        if branch_re.search(branch) or title_re.search(title):
            hits.append(item)
    return hits


def _same_repo(child: dict, parent: dict, provider: str) -> bool:
    if provider == "github":
        base_repo = child.get("base_repo")
        head_repo = parent.get("head_repo")
        return bool(base_repo and head_repo and base_repo.lower() == head_repo.lower())
    target_pid = child.get("target_project_id")
    source_pid = parent.get("source_project_id")
    return type(target_pid) is int and type(source_pid) is int and target_pid == source_pid


def build_execution_waves(targets: list[dict], state: str, provider: str) -> list[dict]:
    if not targets:
        return []
    if state == "merged":
        branch_prefix = "pr" if provider == "github" else "mr"
        for t in targets:
            t["depends_on"] = []
            t["wave"] = 0
            t["suggested_followup_branch"] = f"followup/{branch_prefix}-{t['id']}-review"
        return [{"wave": 0, "target_ids": sorted(t["id"] for t in targets)}]

    parents_by_id: dict[int, list[int]] = {}
    children_by_id: dict[int, list[int]] = {t["id"]: [] for t in targets}
    in_degree: dict[int, int] = {}

    for child in targets:
        cid = child["id"]
        deps: list[int] = []
        for candidate in targets:
            pid = candidate["id"]
            if pid == cid:
                continue
            if child.get("base_ref") == candidate.get("head_ref") and _same_repo(child, candidate, provider):
                deps.append(pid)
        deps.sort()
        parents_by_id[cid] = deps
        in_degree[cid] = len(deps)
        for pid in deps:
            children_by_id[pid].append(cid)

    target_by_id = {t["id"]: t for t in targets}
    waves: list[dict] = []
    ready = sorted(tid for tid, deg in in_degree.items() if deg == 0)
    placed = 0
    wave_idx = 0

    while ready:
        waves.append({"wave": wave_idx, "target_ids": ready})
        next_ready: list[int] = []
        for tid in ready:
            target_by_id[tid]["depends_on"] = parents_by_id[tid]
            target_by_id[tid]["wave"] = wave_idx
            placed += 1
            for cid in children_by_id[tid]:
                in_degree[cid] -= 1
                if in_degree[cid] == 0:
                    next_ready.append(cid)
        ready = sorted(next_ready)
        wave_idx += 1

    if placed != len(targets):
        remaining = sorted(tid for tid, deg in in_degree.items() if deg > 0)
        raise HelperError(
            "dependency_cycle",
            "cycle detected in open PR/MR base-to-head stack",
            {"cycle_target_ids": remaining},
        )
    return waves


def _is_cross_repo_target(item: dict) -> bool:
    if item.get("is_cross_repository") is True:
        return True
    base_repo = item.get("base_repo")
    if isinstance(base_repo, str) and base_repo.strip():
        head_repo = item.get("head_repo")
        return not (isinstance(head_repo, str) and head_repo.strip()) or head_repo.lower() != base_repo.lower()
    target_pid = item.get("target_project_id")
    if type(target_pid) is int:
        source_pid = item.get("source_project_id")
        return (type(source_pid) is not int) or source_pid != target_pid
    return True


def bucket_target(
    item: dict,
    is_draft: bool,
    is_act: bool,
    include_drafts: bool,
    actionable: list[dict],
    skipped_clean: list[dict],
    skipped_drafts: list[dict],
    state: str = "open",
    include_all_open: bool = False,
    skipped_untrusted_heads: list[dict] | None = None,
    sandboxed: bool = False,
    include_forks: bool = False,
    trusted_heads: dict[int, str] | None = None,
) -> None:
    if state == "open":
        if _is_cross_repo_target(item):
            item["untrusted_fork_head"] = True
            item["untrusted_head"] = True
            item["untrusted_reason"] = "cross_repository_fork"
            item["sandbox_required"] = True
            if not (sandboxed and include_forks):
                item["head_trust"] = "untrusted"
                if skipped_untrusted_heads is not None:
                    skipped_untrusted_heads.append(item)
                return
            item["head_trust"] = "sandbox_required"
        else:
            head_sha = _item_head_sha(item)
            item_id = item.get("id")
            trusted_map = trusted_heads or {}
            is_explicitly_trusted = (
                head_sha is not None
                and type(item_id) is int
                and trusted_map.get(item_id) == head_sha
            )
            if is_explicitly_trusted:
                item["untrusted_head"] = False
                item["head_trust"] = "explicit_head_trusted"
                item["sandbox_required"] = False
            elif sandboxed:
                item["untrusted_head"] = True
                item["untrusted_reason"] = "missing_head_oid" if head_sha is None else "untrusted_same_repo_head"
                item["head_trust"] = "sandbox_required"
                item["sandbox_required"] = True
            else:
                item["untrusted_head"] = True
                item["untrusted_reason"] = "missing_head_oid" if head_sha is None else "untrusted_same_repo_head"
                item["head_trust"] = "untrusted"
                item["sandbox_required"] = True
                if skipped_untrusted_heads is not None:
                    skipped_untrusted_heads.append(item)
                return
    if is_draft and not include_drafts:
        skipped_drafts.append(item)
    elif is_act:
        actionable.append(item)
    elif state == "open" and include_all_open:
        item["actionable_reasons"] = ["ci_inspection_pending"]
        actionable.append(item)
    else:
        skipped_clean.append(item)


def compute_coverage(
    total_scanned: int,
    actionable: list,
    skipped_clean: list,
    skipped_drafts: list,
    truncated_by_limit: bool,
    stopped_by_since: bool,
    skipped_untrusted_heads: list | None = None,
) -> dict:
    return {
        "total_scanned": total_scanned,
        "actionable_count": len(actionable),
        "skipped_clean_count": len(skipped_clean),
        "skipped_draft_count": len(skipped_drafts),
        "skipped_untrusted_heads_count": len(skipped_untrusted_heads or []),
        "complete": not truncated_by_limit,
        "truncated_by_limit": truncated_by_limit,
        "stopped_by_since": stopped_by_since,
    }


def _normalize_github_target(node: dict, state: str, reasons: list[str]) -> dict:
    author_obj = node.get("author")
    base_repo_obj = node.get("baseRepository")
    head_repo_obj = node.get("headRepository")
    merge_commit_obj = node.get("mergeCommit")
    base_repo = base_repo_obj.get("nameWithOwner") if isinstance(base_repo_obj, dict) else None
    head_repo = head_repo_obj.get("nameWithOwner") if isinstance(head_repo_obj, dict) else None
    has_base = isinstance(base_repo, str) and bool(base_repo.strip())
    has_head = isinstance(head_repo, str) and bool(head_repo.strip())
    is_cross = bool(node.get("isCrossRepository")) or not (has_base and has_head) or (
        head_repo.lower() != base_repo.lower()
    )
    return {
        "id": node["number"],
        "number": node["number"],
        "title": node.get("title") or "",
        "url": node.get("url") or "",
        "state": state,
        "is_draft": bool(node.get("isDraft")),
        "mergeable": node.get("mergeable"),
        "author": author_obj.get("login") if isinstance(author_obj, dict) else None,
        "base_ref": node.get("baseRefName") or "",
        "base_oid": node.get("baseRefOid"),
        "base_repo": base_repo,
        "head_ref": node.get("headRefName") or "",
        "head_oid": node.get("headRefOid"),
        "head_repo": head_repo,
        "is_cross_repository": is_cross,
        "maintainer_can_modify": node.get("maintainerCanModify"),
        "updated_at": node.get("updatedAt"),
        "merged_at": node.get("mergedAt"),
        "merge_commit_oid": merge_commit_obj.get("oid") if isinstance(merge_commit_obj, dict) else None,
        "actionable_reasons": reasons,
    }


def _fetch_github_open_followups(owner: str, repo_name: str, timeout_s: float) -> list[dict]:
    items: list[dict] = []
    cursor: str | None = None
    while True:
        data = _github_graphql(
            GITHUB_OPEN_FOLLOWUPS_QUERY,
            {"owner": owner, "repo": repo_name, "endCursor": cursor},
            timeout_s,
            "gh graphql OpenFollowups",
        )
        repo_obj = data.get("repository")
        if not isinstance(repo_obj, dict) or not isinstance(repo_obj.get("pullRequests"), dict):
            raise HelperError("malformed_payload", "missing repository.pullRequests in OpenFollowups response")
        prs = repo_obj["pullRequests"]
        for node in prs.get("nodes") or []:
            if isinstance(node, dict):
                items.append({
                    "id": node["number"],
                    "number": node["number"],
                    "title": node.get("title") or "",
                    "url": node.get("url") or "",
                    "head_ref": node.get("headRefName") or "",
                    "base_ref": node.get("baseRefName") or "",
                })
        page_info = prs.get("pageInfo") or {}
        if page_info.get("hasNextPage") is False:
            break
        if page_info.get("hasNextPage") is not True or not page_info.get("endCursor"):
            raise HelperError("incomplete_fetch", "OpenFollowups pagination missing valid pageInfo")
        cursor = page_info["endCursor"]
    return items


def fetch_github_targets(
    repo_slug: str,
    state: str,
    limit: int,
    since_dt: datetime | None,
    base: str | None,
    author: str | None,
    include_drafts: bool,
    timeout_s: float,
    include_all_open: bool = False,
    sandboxed: bool = False,
    include_forks: bool = False,
    trusted_heads: dict[int, str] | None = None,
) -> dict:
    owner, repo_name = repo_slug.split("/")
    gh_state = "OPEN" if state == "open" else "MERGED"
    actionable: list[dict] = []
    skipped_clean: list[dict] = []
    skipped_drafts: list[dict] = []
    skipped_untrusted_heads: list[dict] = []

    cursor: str | None = None
    total_scanned = 0
    truncated_by_limit = False
    stopped_by_since = False

    while True:
        remaining = (limit - total_scanned) if limit > 0 else GITHUB_PAGE_SIZE
        if limit > 0 and remaining <= 0:
            break
        first = min(GITHUB_PAGE_SIZE, remaining)
        data = _github_graphql(
            GITHUB_LIST_QUERY,
            {
                "owner": owner,
                "repo": repo_name,
                "state": gh_state,
                "base": base,
                "first": first,
                "endCursor": cursor,
            },
            timeout_s,
            f"gh graphql ListPRs({gh_state})",
        )
        repo_obj = data.get("repository")
        if not isinstance(repo_obj, dict) or not isinstance(repo_obj.get("pullRequests"), dict):
            raise HelperError("malformed_payload", "missing repository.pullRequests in ListPRs response")
        prs = repo_obj["pullRequests"]
        nodes = prs.get("nodes")
        if not isinstance(nodes, list):
            raise HelperError("malformed_payload", "pullRequests.nodes is not a list")
        page_info = prs.get("pageInfo") or {}
        has_next = page_info.get("hasNextPage")
        if has_next not in (True, False):
            raise HelperError("incomplete_fetch", "pullRequests.pageInfo.hasNextPage missing")

        for idx, node in enumerate(nodes):
            if not isinstance(node, dict) or type(node.get("number")) is not int:
                raise HelperError("malformed_payload", "pull request node missing integer number")
            if since_dt is not None:
                updated_raw = node.get("updatedAt")
                if isinstance(updated_raw, str) and updated_raw.strip():
                    if parse_iso_timestamp(updated_raw, "updatedAt", "malformed_payload") < since_dt:
                        stopped_by_since = True
                        break
            total_scanned += 1
            pr_author = ((node.get("author") or {}).get("login")) if isinstance(node.get("author"), dict) else None
            base_ok = (not base) or (node.get("baseRefName") == base)
            author_ok = (not author) or (bool(pr_author) and pr_author.lower() == author.lower())
            if base_ok and author_ok:
                is_draft = bool(node.get("isDraft"))
                is_act, reasons = classify_github_actionable(node, state)
                item = _normalize_github_target(node, state, reasons)
                bucket_target(
                    item,
                    is_draft,
                    is_act,
                    include_drafts,
                    actionable,
                    skipped_clean,
                    skipped_drafts,
                    state=state,
                    include_all_open=include_all_open,
                    skipped_untrusted_heads=skipped_untrusted_heads,
                    sandboxed=sandboxed,
                    include_forks=include_forks,
                    trusted_heads=trusted_heads,
                )

            if limit > 0 and total_scanned >= limit:
                has_more_on_page = idx + 1 < len(nodes)
                truncated_by_limit = has_more_on_page or bool(has_next)
                break

        if stopped_by_since or (limit > 0 and total_scanned >= limit) or not has_next:
            break
        cursor = page_info.get("endCursor")
        if not cursor:
            raise HelperError("incomplete_fetch", "hasNextPage is true without endCursor")

    if state == "merged":
        open_items = _fetch_github_open_followups(owner, repo_name, timeout_s)
        for item in actionable + skipped_clean + skipped_drafts:
            item["existing_followup_prs"] = match_existing_followups(item["number"], open_items, "github")

    waves = build_execution_waves(actionable, state, "github")
    return {
        "provider": "github",
        "state": state,
        "target_repo": repo_slug,
        "filters": {
            "limit": limit,
            "since": since_dt.isoformat() if since_dt else None,
            "base": base,
            "author": author,
            "include_drafts": include_drafts,
            "include_all_open": include_all_open,
            "sandboxed": sandboxed,
            "include_forks": include_forks,
            "trusted_heads": sorted(f"{k}:{v}" for k, v in (trusted_heads or {}).items()),
        },
        "actionable_targets": actionable,
        "skipped_clean": skipped_clean,
        "skipped_drafts": skipped_drafts,
        "skipped_untrusted_heads": skipped_untrusted_heads,
        "execution_waves": waves,
        "coverage": compute_coverage(
            total_scanned,
            actionable,
            skipped_clean,
            skipped_drafts,
            truncated_by_limit,
            stopped_by_since,
            skipped_untrusted_heads,
        ),
    }


def _fetch_gitlab_mr_page(host: str, project: str, query_params: dict, timeout_s: float) -> list:
    base_path = f"projects/{quote(project, safe='')}/merge_requests"
    endpoint = f"{base_path}?{urlencode(query_params)}"
    payload = _run_json(["glab", "api", "--hostname", host, endpoint, "-X", "GET", "--output", "json"], timeout_s, endpoint)
    if not isinstance(payload, list):
        raise HelperError("malformed_payload", f"expected JSON array from {endpoint}", {"endpoint": endpoint})
    return payload


def _normalize_gitlab_target(mr: dict, state: str, reasons: list[str]) -> dict:
    author_obj = mr.get("author")
    target_pid = mr.get("target_project_id")
    source_pid = mr.get("source_project_id")
    diff_refs = mr.get("diff_refs")
    raw_sha = mr.get("sha") or (diff_refs.get("head_sha") if isinstance(diff_refs, dict) else None)
    is_cross = (type(target_pid) is not int) or (type(source_pid) is not int) or (source_pid != target_pid)
    return {
        "id": mr["iid"],
        "iid": mr["iid"],
        "title": mr.get("title") or "",
        "url": mr.get("web_url") or "",
        "state": state,
        "is_draft": bool(mr.get("draft") or mr.get("work_in_progress")),
        "detailed_merge_status": mr.get("detailed_merge_status"),
        "has_conflicts": bool(mr.get("has_conflicts")),
        "author": author_obj.get("username") if isinstance(author_obj, dict) else None,
        "base_ref": mr.get("target_branch") or "",
        "head_ref": mr.get("source_branch") or "",
        "head_sha": raw_sha,
        "target_project_id": target_pid,
        "source_project_id": source_pid,
        "is_cross_repository": is_cross,
        "updated_at": mr.get("updated_at"),
        "merged_at": mr.get("merged_at"),
        "merge_commit_sha": mr.get("merge_commit_sha"),
        "actionable_reasons": reasons,
    }


def _fetch_gitlab_open_followups(host: str, project: str, timeout_s: float) -> list[dict]:
    items: list[dict] = []
    page = 1
    while True:
        rows = _fetch_gitlab_mr_page(
            host,
            project,
            {"state": "opened", "order_by": "updated_at", "sort": "desc", "per_page": GITLAB_PER_PAGE, "page": page},
            timeout_s,
        )
        for mr in rows:
            if isinstance(mr, dict) and type(mr.get("iid")) is int:
                items.append({
                    "id": mr["iid"],
                    "iid": mr["iid"],
                    "title": mr.get("title") or "",
                    "url": mr.get("web_url") or "",
                    "head_ref": mr.get("source_branch") or "",
                    "base_ref": mr.get("target_branch") or "",
                })
        if len(rows) < GITLAB_PER_PAGE:
            break
        page += 1
    return items


def _gitlab_per_page(limit: int) -> int:
    if 0 < limit < GITLAB_PER_PAGE:
        return limit + 1
    return GITLAB_PER_PAGE


def fetch_gitlab_targets(
    host: str,
    project: str,
    state: str,
    limit: int,
    since_dt: datetime | None,
    base: str | None,
    author: str | None,
    include_drafts: bool,
    timeout_s: float,
    include_all_open: bool = False,
    sandboxed: bool = False,
    include_forks: bool = False,
    trusted_heads: dict[int, str] | None = None,
) -> dict:
    gl_state = "opened" if state == "open" else "merged"
    actionable: list[dict] = []
    skipped_clean: list[dict] = []
    skipped_drafts: list[dict] = []
    skipped_untrusted_heads: list[dict] = []

    page = 1
    total_scanned = 0
    truncated_by_limit = False
    stopped_by_since = False
    per_page = _gitlab_per_page(limit)

    while True:
        if limit > 0 and total_scanned >= limit:
            break
        params: dict = {
            "state": gl_state,
            "order_by": "updated_at",
            "sort": "desc",
            "per_page": per_page,
            "page": page,
        }
        if base:
            params["target_branch"] = base
        if author:
            params["author_username"] = author
        if since_dt is not None:
            params["updated_after"] = since_dt.isoformat()

        rows = _fetch_gitlab_mr_page(host, project, params, timeout_s)
        if not rows:
            break

        for idx, mr in enumerate(rows):
            if not isinstance(mr, dict) or type(mr.get("iid")) is not int:
                raise HelperError("malformed_payload", "merge request entry missing integer iid")
            if since_dt is not None:
                updated_raw = mr.get("updated_at")
                if isinstance(updated_raw, str) and updated_raw.strip():
                    if parse_iso_timestamp(updated_raw, "updated_at", "malformed_payload") < since_dt:
                        stopped_by_since = True
                        break
            total_scanned += 1
            mr_author = ((mr.get("author") or {}).get("username")) if isinstance(mr.get("author"), dict) else None
            base_ok = (not base) or (mr.get("target_branch") == base)
            author_ok = (not author) or (bool(mr_author) and mr_author.lower() == author.lower())
            if base_ok and author_ok:
                is_draft = bool(mr.get("draft") or mr.get("work_in_progress"))
                is_act, reasons = classify_gitlab_actionable(mr, state)
                item = _normalize_gitlab_target(mr, state, reasons)
                bucket_target(
                    item,
                    is_draft,
                    is_act,
                    include_drafts,
                    actionable,
                    skipped_clean,
                    skipped_drafts,
                    state=state,
                    include_all_open=include_all_open,
                    skipped_untrusted_heads=skipped_untrusted_heads,
                    sandboxed=sandboxed,
                    include_forks=include_forks,
                    trusted_heads=trusted_heads,
                )

            if limit > 0 and total_scanned >= limit:
                has_more_on_page = idx + 1 < len(rows)
                if has_more_on_page:
                    truncated_by_limit = True
                elif len(rows) == GITLAB_PER_PAGE:
                    probe = _fetch_gitlab_mr_page(host, project, {**params, "per_page": 1, "page": total_scanned + 1}, timeout_s)
                    truncated_by_limit = len(probe) > 0
                break

        if stopped_by_since or (limit > 0 and total_scanned >= limit) or len(rows) < per_page:
            break
        page += 1

    if state == "merged":
        open_items = _fetch_gitlab_open_followups(host, project, timeout_s)
        for item in actionable + skipped_clean + skipped_drafts:
            item["existing_followup_mrs"] = match_existing_followups(item["iid"], open_items, "gitlab")

    waves = build_execution_waves(actionable, state, "gitlab")
    return {
        "provider": "gitlab",
        "state": state,
        "host": host,
        "project": project,
        "filters": {
            "limit": limit,
            "since": since_dt.isoformat() if since_dt else None,
            "base": base,
            "author": author,
            "include_drafts": include_drafts,
            "include_all_open": include_all_open,
            "sandboxed": sandboxed,
            "include_forks": include_forks,
            "trusted_heads": sorted(f"{k}:{v}" for k, v in (trusted_heads or {}).items()),
        },
        "actionable_targets": actionable,
        "skipped_clean": skipped_clean,
        "skipped_drafts": skipped_drafts,
        "skipped_untrusted_heads": skipped_untrusted_heads,
        "execution_waves": waves,
        "coverage": compute_coverage(
            total_scanned,
            actionable,
            skipped_clean,
            skipped_drafts,
            truncated_by_limit,
            stopped_by_since,
            skipped_untrusted_heads,
        ),
    }


def _expect_helper_error(fn, expected_code: str, label: str) -> None:
    try:
        fn()
    except HelperError as err:
        if err.code != expected_code:
            raise AssertionError(f"{label}: expected error {expected_code!r}, got {err.code!r}") from err
        return
    raise AssertionError(f"{label}: expected HelperError({expected_code!r}), succeeded instead")


def run_self_check() -> int:
    checks_run = 0

    gh_stack = [
        {"id": 9, "base_ref": "main", "head_ref": "feat-a", "base_repo": "acme/app", "head_repo": "fork-user/app"},
        {"id": 10, "base_ref": "main", "head_ref": "feat-a", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 11, "base_ref": "feat-a", "head_ref": "feat-b", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 12, "base_ref": "feat-b", "head_ref": "feat-c", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 16, "base_ref": "fork-only", "head_ref": "feat-y", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 17, "base_ref": "main", "head_ref": "fork-only", "base_repo": "acme/app", "head_repo": "fork-user/app"},
    ]
    waves = build_execution_waves(gh_stack, "open", "github")
    assert waves == [
        {"wave": 0, "target_ids": [9, 10, 16, 17]},
        {"wave": 1, "target_ids": [11]},
        {"wave": 2, "target_ids": [12]},
    ], f"unexpected waves: {waves}"
    by_id = {item["id"]: item for item in gh_stack}
    assert by_id[11]["depends_on"] == [10], "stacked child must depend only on same-repo parent #10, not fork #9"
    assert by_id[16]["depends_on"] == [], "in-repo branch matching a fork head_ref must not form a false parent edge"
    checks_run += 1

    gl_stack = [
        {"id": 3, "base_ref": "main", "head_ref": "s-1", "target_project_id": 77, "source_project_id": 999},
        {"id": 4, "base_ref": "s-1", "head_ref": "s-2", "target_project_id": 77, "source_project_id": 77},
    ]
    gl_waves = build_execution_waves(gl_stack, "open", "gitlab")
    assert gl_waves == [{"wave": 0, "target_ids": [3, 4]}]
    assert gl_stack[1]["depends_on"] == []
    checks_run += 1

    cyclic = [
        {"id": 1, "base_ref": "b", "head_ref": "a", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 2, "base_ref": "a", "head_ref": "b", "base_repo": "acme/app", "head_repo": "acme/app"},
    ]
    _expect_helper_error(lambda: build_execution_waves(cyclic, "open", "github"), "dependency_cycle", "cycle detection")
    checks_run += 1

    merged_targets = [{"id": 51, "number": 51}, {"id": 12, "number": 12}]
    merged_waves = build_execution_waves(merged_targets, "merged", "github")
    assert merged_waves == [{"wave": 0, "target_ids": [12, 51]}]
    assert merged_targets[0]["suggested_followup_branch"] == "followup/pr-51-review"
    checks_run += 1

    clean_open_pr = {
        "author": {"login": "alice"},
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": True}]},
        "comments": {
            "totalCount": 3,
            "pageInfo": {"hasNextPage": False},
            "nodes": [
                {"author": {"login": "alice"}, "body": "author note", "createdAt": "2026-12-01T10:00:00Z"},
                {"author": {"login": "codecov"}, "body": "coverage ok", "createdAt": "2026-12-01T10:01:00Z"},
                {"author": {"login": "bob"}, "body": "   ", "createdAt": "2026-12-01T10:02:00Z"},
            ],
        },
        "reviews": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"author": {"login": "bob"}, "body": "", "state": "APPROVED"}]},
    }
    act, reasons = classify_github_actionable(clean_open_pr, "open")
    assert not act and reasons == [], f"clean open PR flagged unexpectedly: {reasons}"
    checks_run += 1

    truncated_threads_pr = {
        **clean_open_pr,
        "reviewThreads": {"totalCount": 51, "pageInfo": {"hasNextPage": True}, "nodes": [{"isResolved": True}]},
    }
    act, reasons = classify_github_actionable(truncated_threads_pr, "open")
    assert act and "truncated_review_threads" in reasons
    checks_run += 1

    ghost_pr = {
        "author": None,
        "reviewThreads": {"totalCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": None, "body": "fix null check", "createdAt": "2026-12-01T10:00:00Z"}],
        },
        "reviews": {"totalCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
    }
    act, reasons = classify_github_actionable(ghost_pr, "open")
    assert act and "top_level_comments" in reasons
    checks_run += 1

    pre_merge_only = {
        "author": {"login": "alice"},
        "mergedAt": "2026-12-02T12:00:00Z",
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": True}]},
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "looks good", "createdAt": "2026-12-02T11:59:59Z"}],
        },
        "reviews": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "nit pre-merge", "state": "COMMENTED", "submittedAt": "2026-12-02T11:00:00Z"}],
        },
    }
    act, reasons = classify_github_actionable(pre_merge_only, "merged")
    assert not act and reasons == [], f"pre-merge clean PR flagged: {reasons}"
    checks_run += 1

    post_merge_equal_ts = {
        **pre_merge_only,
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "bug found in prod", "createdAt": "2026-12-02T12:00:00Z"}],
        },
    }
    act, reasons = classify_github_actionable(post_merge_equal_ts, "merged")
    assert act and "post_merge_comments" in reasons
    checks_run += 1

    unresolved_merged = {
        **pre_merge_only,
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": False}]},
    }
    act, reasons = classify_github_actionable(unresolved_merged, "merged")
    assert act and "unresolved_threads" in reasons
    checks_run += 1

    open_candidates = [
        {"number": 100, "title": "Fix bug", "url": "u1", "head_ref": "followup/pr-42-review", "base_ref": "main"},
        {"number": 101, "title": "Follow-up for #420", "url": "u2", "head_ref": "followup/pr-420-review", "base_ref": "main"},
        {"number": 102, "title": "Follow-up for #42 review comments", "url": "u3", "head_ref": "misc-branch", "base_ref": "main"},
        {"number": 103, "title": "Follow-up for #4", "url": "u4", "head_ref": "followup/pr-4", "base_ref": "main"},
    ]
    hits_42 = [h["number"] for h in match_existing_followups(42, open_candidates, "github")]
    assert hits_42 == [100, 102], f"unexpected follow-up hits for #42: {hits_42}"
    hits_4 = [h["number"] for h in match_existing_followups(4, open_candidates, "github")]
    assert hits_4 == [103], f"unexpected follow-up hits for #4: {hits_4}"
    gl_open = [
        {"iid": 9, "title": "Follow-up for !42", "url": "g1", "head_ref": "other", "base_ref": "main"},
        {"iid": 10, "title": "Follow-up for !420", "url": "g2", "head_ref": "followup/mr-420-review", "base_ref": "main"},
    ]
    gl_hits = [h["iid"] for h in match_existing_followups(42, gl_open, "gitlab")]
    assert gl_hits == [9], f"unexpected GitLab follow-up hits: {gl_hits}"
    checks_run += 1

    _expect_helper_error(lambda: check_host("https://gitlab.com"), "usage", "host URL rejection")
    _expect_helper_error(lambda: check_project("noslash"), "usage", "project without slash rejection")
    _expect_helper_error(lambda: check_repo("bad"), "usage", "repo without slash rejection")
    _expect_helper_error(lambda: parse_iso_timestamp("2026-12-01T10:00:00"), "usage", "naive timestamp rejection")
    _expect_helper_error(lambda: check_limit(-1), "usage", "negative limit rejection")
    _expect_helper_error(lambda: check_include_all_open(True, "merged"), "usage", "--include-all-open merged rejection")
    assert check_include_all_open(True, "open") is True and check_include_all_open(False, "merged") is False
    checks_run += 1

    cov_limit = compute_coverage(20, [1], [2], [], truncated_by_limit=True, stopped_by_since=False)
    assert cov_limit["truncated_by_limit"] is True and cov_limit["complete"] is False
    cov_since = compute_coverage(12, [1], [], [2], truncated_by_limit=False, stopped_by_since=True)
    assert cov_since["stopped_by_since"] is True and cov_since["truncated_by_limit"] is False and cov_since["complete"] is True
    assert check_limit(None) == 0
    assert check_limit(20) == 20
    assert _gitlab_per_page(0) == GITLAB_PER_PAGE and _gitlab_per_page(20) == 21 and _gitlab_per_page(150) == GITLAB_PER_PAGE
    gl_act, gl_reasons = classify_gitlab_actionable({"blocking_discussions_resolved": True, "user_notes_count": 0})
    assert not gl_act and gl_reasons == []
    gl_act2, gl_reasons2 = classify_gitlab_actionable({"blocking_discussions_resolved": False, "user_notes_count": 0})
    assert gl_act2 and "unresolved_discussions" in gl_reasons2
    gh_conflict_pr = {**clean_open_pr, "mergeable": "CONFLICTING"}
    gh_conf_act, gh_conf_reasons = classify_github_actionable(gh_conflict_pr, "open")
    assert gh_conf_act and "merge_conflicts" in gh_conf_reasons
    gh_mergeable_act, gh_mergeable_reasons = classify_github_actionable({**clean_open_pr, "mergeable": "MERGEABLE"}, "open")
    assert not gh_mergeable_act and gh_mergeable_reasons == []
    gl_conf_act, gl_conf_reasons = classify_gitlab_actionable(
        {"blocking_discussions_resolved": True, "user_notes_count": 0, "detailed_merge_status": "conflict", "has_conflicts": True},
        "open",
    )
    assert gl_conf_act and "merge_conflicts" in gl_conf_reasons
    sha_a = "a" * 40
    sha_b = "b" * 40
    sha_c = "c" * 40
    b_act: list[dict] = []
    b_clean: list[dict] = []
    b_drafts: list[dict] = []
    same_1 = {"id": 1, "base_repo": "acme/app", "head_repo": "acme/app", "head_oid": sha_a}
    same_2 = {"id": 2, "base_repo": "acme/app", "head_repo": "acme/app", "head_oid": sha_b}
    bucket_target(dict(same_1), is_draft=True, is_act=True, include_drafts=False, actionable=b_act, skipped_clean=b_clean, skipped_drafts=b_drafts, sandboxed=True)
    bucket_target(dict(same_2), is_draft=True, is_act=True, include_drafts=True, actionable=b_act, skipped_clean=b_clean, skipped_drafts=b_drafts, sandboxed=True)
    assert [x["id"] for x in b_drafts] == [1] and [x["id"] for x in b_act] == [2] and b_clean == []
    watch_act: list[dict] = []
    watch_clean: list[dict] = []
    watch_drafts: list[dict] = []
    clean_root = {
        "id": 50,
        "base_ref": "main",
        "head_ref": "feat-clean",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "head_oid": sha_a,
        "actionable_reasons": [],
    }
    clean_draft = {
        "id": 51,
        "base_ref": "main",
        "head_ref": "feat-draft",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "head_oid": sha_b,
        "actionable_reasons": [],
    }
    feedback_child = {
        "id": 52,
        "base_ref": "feat-clean",
        "head_ref": "feat-child",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "head_oid": sha_c,
        "actionable_reasons": ["unresolved_threads"],
    }
    bucket_target(dict(clean_root), is_draft=False, is_act=False, include_drafts=False, actionable=b_act[:0], skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=False, sandboxed=True)
    assert [x["id"] for x in watch_clean] == [50]
    bucket_target(dict(clean_root), is_draft=False, is_act=False, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True, sandboxed=True)
    bucket_target(dict(clean_draft), is_draft=True, is_act=False, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True, sandboxed=True)
    bucket_target(dict(feedback_child), is_draft=False, is_act=True, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True, sandboxed=True)
    assert [x["id"] for x in watch_act] == [50, 52]
    assert watch_act[0]["actionable_reasons"] == ["ci_inspection_pending"]
    assert [x["id"] for x in watch_drafts] == [51] and watch_drafts[0]["actionable_reasons"] == []
    watch_waves = build_execution_waves(watch_act, "open", "github")
    assert watch_waves == [{"wave": 0, "target_ids": [50]}, {"wave": 1, "target_ids": [52]}]
    checks_run += 1

    fork_ro = {
        "id": 60,
        "base_ref": "main",
        "head_ref": "evil",
        "base_repo": "acme/app",
        "head_repo": "contrib/app",
        "head_oid": sha_a,
        "is_cross_repository": True,
        "maintainer_can_modify": False,
        "actionable_reasons": ["unresolved_threads"],
    }
    fork_rw = {
        "id": 61,
        "base_ref": "main",
        "head_ref": "fork-clean",
        "base_repo": "acme/app",
        "head_repo": "contrib/app",
        "head_oid": sha_b,
        "is_cross_repository": True,
        "maintainer_can_modify": True,
        "actionable_reasons": [],
    }
    same_repo_open = {
        "id": 62,
        "base_ref": "main",
        "head_ref": "local-fix",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "head_oid": sha_c,
        "is_cross_repository": False,
        "actionable_reasons": ["unresolved_threads"],
    }
    missing_repo_open = {
        "id": 63,
        "base_ref": "main",
        "head_ref": "ghost-fix",
        "head_oid": sha_a,
        "actionable_reasons": ["unresolved_threads"],
    }
    f_act: list[dict] = []
    f_clean: list[dict] = []
    f_drafts: list[dict] = []
    f_skipped_heads: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_heads=f_skipped_heads)
    bucket_target(dict(fork_rw), is_draft=False, is_act=False, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_heads=f_skipped_heads)
    bucket_target(dict(same_repo_open), is_draft=False, is_act=True, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_heads=f_skipped_heads)
    bucket_target(dict(missing_repo_open), is_draft=False, is_act=True, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_heads=f_skipped_heads)
    assert [x["id"] for x in f_skipped_heads] == [60, 61, 62, 63]
    assert f_act == [] and build_execution_waves(f_act, "open", "github") == []
    assert f_skipped_heads[0]["untrusted_reason"] == "cross_repository_fork"
    assert f_skipped_heads[2]["untrusted_reason"] == "untrusted_same_repo_head"
    assert f_skipped_heads[2]["head_trust"] == "untrusted"
    assert f_skipped_heads[3]["untrusted_head"] is True

    th_act: list[dict] = []
    th_skipped: list[dict] = []
    trusted_map = {62: sha_c, 60: sha_a}
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=th_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=th_skipped, trusted_heads=trusted_map)
    bucket_target(dict(same_repo_open), is_draft=False, is_act=True, include_drafts=False, actionable=th_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=th_skipped, trusted_heads=trusted_map)
    assert [x["id"] for x in th_act] == [62] and [x["id"] for x in th_skipped] == [60]
    assert th_act[0]["head_trust"] == "explicit_head_trusted" and th_act[0]["sandbox_required"] is False and th_act[0]["untrusted_head"] is False

    moved_head_act: list[dict] = []
    moved_head_skipped: list[dict] = []
    moved_same_repo = {**same_repo_open, "head_oid": sha_a}
    bucket_target(moved_same_repo, is_draft=False, is_act=True, include_drafts=False, actionable=moved_head_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=moved_head_skipped, trusted_heads=trusted_map)
    assert moved_head_act == [] and [x["id"] for x in moved_head_skipped] == [62]

    sb_only_act: list[dict] = []
    sb_only_skipped: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=sb_only_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=sb_only_skipped, sandboxed=True, include_forks=False)
    bucket_target(dict(same_repo_open), is_draft=False, is_act=True, include_drafts=False, actionable=sb_only_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=sb_only_skipped, sandboxed=True, include_forks=False)
    assert [x["id"] for x in sb_only_act] == [62] and [x["id"] for x in sb_only_skipped] == [60]
    assert sb_only_act[0]["head_trust"] == "sandbox_required" and sb_only_act[0]["sandbox_required"] is True

    sb_forks_act: list[dict] = []
    sb_forks_skipped: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=sb_forks_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=sb_forks_skipped, sandboxed=True, include_forks=True)
    bucket_target(dict(same_repo_open), is_draft=False, is_act=True, include_drafts=False, actionable=sb_forks_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_heads=sb_forks_skipped, sandboxed=True, include_forks=True)
    assert [x["id"] for x in sb_forks_act] == [60, 62] and sb_forks_skipped == []
    assert all(x["sandbox_required"] is True and x["head_trust"] == "sandbox_required" for x in sb_forks_act)
    assert sb_forks_act[0]["untrusted_fork_head"] is True

    m_act: list[dict] = []
    m_heads: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=m_act, skipped_clean=[], skipped_drafts=[], state="merged", include_all_open=False, skipped_untrusted_heads=m_heads)
    assert [x["id"] for x in m_act] == [60] and m_heads == []

    _expect_helper_error(lambda: check_sandbox_and_forks(False, True, "open"), "usage", "--include-forks without --sandboxed")
    _expect_helper_error(lambda: check_sandbox_and_forks(True, False, "merged"), "usage", "--sandboxed merged rejection")
    _expect_helper_error(lambda: check_sandbox_and_forks(True, True, "merged"), "usage", "--include-forks merged rejection")
    assert check_sandbox_and_forks(True, True, "open") == (True, True)
    assert check_sandbox_and_forks(False, False, "merged") == (False, False)
    _expect_helper_error(lambda: parse_trusted_heads([f"62:{sha_c}"], "merged"), "usage", "--trust-head merged rejection")
    _expect_helper_error(lambda: parse_trusted_heads(["bad"], "open"), "usage", "--trust-head bad syntax rejection")
    _expect_helper_error(lambda: parse_trusted_heads(["0:" + sha_a], "open"), "usage", "--trust-head zero id rejection")
    _expect_helper_error(lambda: parse_trusted_heads(["62:abc"], "open"), "usage", "--trust-head short sha rejection")
    _expect_helper_error(lambda: parse_trusted_heads([f"62:{sha_a}", f"62:{sha_b}"], "open"), "usage", "--trust-head conflict rejection")
    assert parse_trusted_heads([f"62:{sha_c.upper()}"], "open") == {62: sha_c}
    gl_fork = _normalize_gitlab_target({"iid": 7, "target_project_id": 10, "source_project_id": 20}, "open", [])
    gl_missing_src = _normalize_gitlab_target({"iid": 8, "target_project_id": 10}, "open", [])
    gl_same = _normalize_gitlab_target({"iid": 9, "target_project_id": 10, "source_project_id": 10, "diff_refs": {"head_sha": sha_a}}, "open", [])
    assert gl_fork["is_cross_repository"] is True and gl_missing_src["is_cross_repository"] is True and gl_same["is_cross_repository"] is False and gl_same["head_sha"] == sha_a
    checks_run += 1

    cli_since = "2026-12-01T00:00:00Z"
    cli_new_updated = "2026-12-15T00:00:00Z"
    cli_old_updated = "2025-01-01T00:00:00Z"
    cli_merged_at = "2026-12-10T00:00:00Z"
    cli_old_merged_at = "2024-12-01T00:00:00Z"
    cli_sha_trusted = "11" * 20
    cli_sha_moved = "22" * 20
    cli_sha_fork = "44" * 20
    cli_sha_stale = "33" * 20

    @dataclass(frozen=True)
    class CliNodeOverride:
        is_draft: bool | None = None
        unresolved: bool | None = None
        post_merge_note: bool | None = None
        author: str | None = None
        base_ref: str | None = None
        head_oid: str | None = None
        is_cross: bool | None = None
        head_repo: str | None = None
        updated_at: str | None = None
        merged_at_value: str | None = None
        username: str | None = None
        target_branch: str | None = None
        sha: str | None = None
        source_pid: int | None = None
        draft: bool | None = None
        actionable: bool | None = None

    def _cli_conn(nodes: list[dict[str, object]]) -> dict[str, object]:
        return {"totalCount": len(nodes), "pageInfo": {"hasNextPage": False}, "nodes": nodes}

    def _cli_gh_node(number: int, *, merged: bool = False, over: CliNodeOverride | None = None) -> dict[str, object]:
        o = over or CliNodeOverride()
        is_draft = bool(o.is_draft) if o.is_draft is not None else False
        unresolved = bool(o.unresolved) if o.unresolved is not None else False
        post_merge_note = bool(o.post_merge_note) if o.post_merge_note is not None else False
        author = o.author or "alice"
        base_ref = o.base_ref or "main"
        head_oid = o.head_oid if o.head_oid is not None else f"{number:040x}"
        is_cross = bool(o.is_cross) if o.is_cross is not None else False
        head_repo = o.head_repo or "acme/app"
        updated_at = o.updated_at or cli_new_updated
        merged_at = o.merged_at_value if o.merged_at_value is not None else (cli_merged_at if merged else None)
        comments: list[dict[str, object]] = []
        if post_merge_note and merged_at is not None:
            comments = [
                {
                    "author": {"login": "bob"},
                    "body": f"post-merge follow-up on {number}",
                    "createdAt": merged_at,
                }
            ]
        return {
            "number": number,
            "title": f"CLI fixture PR {number}",
            "url": f"https://github.invalid/acme/app/pull/{number}",
            "state": "MERGED" if merged else "OPEN",
            "isDraft": is_draft,
            "mergeable": "MERGEABLE",
            "baseRefName": base_ref,
            "baseRefOid": "b" * 40,
            "headRefName": f"feat-{number}",
            "headRefOid": head_oid,
            "isCrossRepository": is_cross,
            "maintainerCanModify": not is_cross,
            "updatedAt": updated_at,
            "mergedAt": merged_at,
            "mergeCommit": {"oid": "d" * 40} if merged else None,
            "author": {"login": author},
            "baseRepository": {"nameWithOwner": "acme/app"},
            "headRepository": {"nameWithOwner": head_repo},
            "reviewThreads": _cli_conn([{"isResolved": not unresolved}]),
            "comments": _cli_conn(comments),
            "reviews": _cli_conn([]),
        }

    def _cli_gl_row(iid: int, *, merged: bool = False, over: CliNodeOverride | None = None) -> dict[str, object]:
        o = over or CliNodeOverride()
        draft = bool(o.draft) if o.draft is not None else False
        actionable = bool(o.actionable) if o.actionable is not None else False
        username = o.username or "alice"
        target_branch = o.target_branch or "main"
        sha = o.sha if o.sha is not None else f"{iid:040x}"
        source_pid = o.source_pid if o.source_pid is not None else 77
        merged_at = o.merged_at_value if o.merged_at_value is not None else (cli_merged_at if merged else None)
        if o.updated_at is not None:
            updated_at = o.updated_at
        elif merged_at == cli_old_merged_at:
            updated_at = cli_old_updated
        else:
            updated_at = cli_new_updated
        return {
            "iid": iid,
            "title": f"CLI fixture MR {iid}",
            "web_url": f"https://gitlab.invalid/group/proj/-/merge_requests/{iid}",
            "draft": draft,
            "work_in_progress": False,
            "blocking_discussions_resolved": True,
            "user_notes_count": 1 if actionable else 0,
            "detailed_merge_status": "mergeable",
            "has_conflicts": False,
            "author": {"username": username},
            "target_branch": target_branch,
            "source_branch": f"feat-{iid}",
            "target_project_id": 77,
            "source_project_id": source_pid,
            "sha": sha,
            "diff_refs": {"head_sha": sha},
            "updated_at": updated_at,
            "merged_at": merged_at,
            "merge_commit_sha": "d" * 40 if merged else None,
        }

    cli_gh_merged_nodes: list[dict[str, object]] = []
    for n in range(1001, 1051):
        cli_gh_merged_nodes.append(
            _cli_gh_node(
                n,
                merged=True,
                over=CliNodeOverride(
                    post_merge_note=(1001 <= n <= 1011),
                    author="dave" if 1001 <= n <= 1005 else "alice",
                    base_ref="release" if 1001 <= n <= 1010 else "main",
                ),
            )
        )
    for n in range(1051, 1102):
        in_window = n <= 1060
        cli_gh_merged_nodes.append(
            _cli_gh_node(
                n,
                merged=True,
                over=CliNodeOverride(
                    post_merge_note=in_window,
                    updated_at=cli_new_updated if in_window else cli_old_updated,
                    merged_at_value=cli_merged_at if in_window else cli_old_merged_at,
                ),
            )
        )

    cli_gh_open_nodes: list[dict[str, object]] = [_cli_gh_node(n) for n in range(3001, 3051)] + [
        _cli_gh_node(3101, over=CliNodeOverride(is_draft=True)),
        _cli_gh_node(3102, over=CliNodeOverride(head_oid=cli_sha_trusted)),
        _cli_gh_node(
            3103,
            over=CliNodeOverride(unresolved=True, is_cross=True, head_repo="contrib/app", head_oid=cli_sha_fork),
        ),
        _cli_gh_node(3104, over=CliNodeOverride(head_oid=cli_sha_moved)),
        *[_cli_gh_node(n) for n in range(3105, 3111)],
    ]

    cli_gl_merged_rows: list[dict[str, object]] = []
    for iid in range(3001, 3101):
        cli_gl_merged_rows.append(
            _cli_gl_row(
                iid,
                merged=True,
                over=CliNodeOverride(
                    actionable=(3001 <= iid <= 3011),
                    username="dave" if 3001 <= iid <= 3005 else "alice",
                    target_branch="release" if 3001 <= iid <= 3010 else "main",
                ),
            )
        )
    for iid in range(3101, 3152):
        in_window = iid <= 3110
        cli_gl_merged_rows.append(
            _cli_gl_row(
                iid,
                merged=True,
                over=CliNodeOverride(
                    actionable=in_window,
                    updated_at=cli_new_updated if in_window else cli_old_updated,
                    merged_at_value=cli_merged_at if in_window else cli_old_merged_at,
                ),
            )
        )

    cli_gl_open_rows: list[dict[str, object]] = [_cli_gl_row(iid) for iid in range(4001, 4101)] + [
        _cli_gl_row(4101, over=CliNodeOverride(draft=True)),
        _cli_gl_row(4102, over=CliNodeOverride(sha=cli_sha_trusted)),
        _cli_gl_row(4103, over=CliNodeOverride(source_pid=999, sha=cli_sha_fork)),
        _cli_gl_row(4104, over=CliNodeOverride(sha=cli_sha_moved)),
        *[_cli_gl_row(iid) for iid in range(4105, 4111)],
    ]

    cli_gh_merged_expected = sorted(list(range(1001, 1012)) + list(range(1051, 1061)))
    cli_gh_open_untrusted_ids = (set(range(3001, 3051)) | {3101, 3103, 3104} | set(range(3105, 3111)))
    cli_gl_merged_expected = list(range(3001, 3012)) + list(range(3101, 3111))

    with tempfile.TemporaryDirectory(prefix="list-pr-targets-cli-") as cli_tmp:
        cli_root = Path(cli_tmp)
        cli_bin_dir = cli_root / "bin"
        cli_bin_dir.mkdir()

        def _write_cli_file(directory: Path, name: str, content: str) -> Path:
            path = directory / name
            path.write_text(content, encoding="utf-8")
            path.chmod(0o755)
            return path

        gh_stub_source = "\n".join(
            [
                f"#!{os.path.abspath(sys.executable)}",
                "import json, os, sys",
                "",
                "FIXTURE = os.environ['FIXTURE_DIR']",
                "LOG = os.environ.get('STUB_LOG')",
                "",
                "def load(name):",
                "    with open(os.path.join(FIXTURE, name), encoding='utf-8') as fh:",
                "        return json.load(fh)",
                "",
                "def note(entry):",
                "    if LOG:",
                "        with open(LOG, 'a', encoding='utf-8') as fh:",
                "            fh.write(json.dumps(entry) + '\\n')",
                "",
                "args = sys.argv[1:]",
                "if args[:2] == ['repo', 'view']:",
                "    print('acme/app')",
                "    raise SystemExit(0)",
                "if args[:2] != ['api', 'graphql']:",
                "    raise SystemExit(2)",
                "body = json.load(sys.stdin)",
                "query = body.get('query', '')",
                "variables = body.get('variables') or {}",
                "if 'OpenFollowups' in query:",
                "    note({'tool': 'gh', 'kind': 'followups'})",
                "    print(json.dumps({'data': {'repository': {'pullRequests': {'nodes': [], 'pageInfo': {'hasNextPage': False, 'endCursor': None}}}}}))",
                "    raise SystemExit(0)",
                "state = (variables.get('state') or 'OPEN').lower()",
                "cursor = variables.get('endCursor') or 'first'",
                "first = variables.get('first')",
                "note({'tool': 'gh', 'kind': 'list', 'state': state, 'cursor': cursor, 'first': first})",
                "fx = load(f'gh_{state}.json')",
                "nodes = fx['nodes']",
                "page = fx['pages'].get(cursor)",
                "if page is None:",
                "    out = {'nodes': [], 'pageInfo': {'hasNextPage': False, 'endCursor': None}}",
                "else:",
                "    start = page.get('start', 0)",
                "    take = page.get('first')",
                "    if type(first) is int and first > 0:",
                "        take = min(take, first)",
                "    page_nodes = nodes[start:start + take] if type(take) is int and take >= 0 else nodes[start:]",
                "    out = {'nodes': page_nodes, 'pageInfo': {'hasNextPage': page.get('hasNext', False), 'endCursor': page.get('endCursor')}}",
                "print(json.dumps({'data': {'repository': {'pullRequests': out}}}))",
                "",
            ]
        )
        glab_stub_source = "\n".join(
            [
                f"#!{os.path.abspath(sys.executable)}",
                "import json, os, sys",
                "from urllib.parse import parse_qs",
                "",
                "FIXTURE = os.environ['FIXTURE_DIR']",
                "LOG = os.environ.get('STUB_LOG')",
                "",
                "def note(entry):",
                "    if LOG:",
                "        with open(LOG, 'a', encoding='utf-8') as fh:",
                "            fh.write(json.dumps(entry) + '\\n')",
                "",
                "endpoint = next((a for a in sys.argv if 'merge_requests' in a), '')",
                "query = endpoint.split('?', 1)[1] if '?' in endpoint else ''",
                "params = parse_qs(query)",
                "state = (params.get('state') or ['opened'])[0]",
                "try:",
                "    page = int((params.get('page') or ['1'])[0])",
                "    per_page = int((params.get('per_page') or ['100'])[0])",
                "except ValueError:",
                "    page, per_page = 1, 100",
                "with open(os.path.join(FIXTURE, f'gl_{state}.json'), encoding='utf-8') as fh:",
                "    rows = json.load(fh)",
                "note({'tool': 'glab', 'state': state, 'page': page, 'per_page': per_page})",
                "if not isinstance(rows, list):",
                "    print(json.dumps(rows))",
                "    raise SystemExit(0)",
                "start = max(0, (page - 1) * per_page)",
                "print(json.dumps(rows[start:start + per_page]))",
                "",
            ]
        )

        gh_good_dir = cli_root / "gh-good"
        gh_bad_dir = cli_root / "gh-bad"
        gl_good_dir = cli_root / "gl-good"
        gl_bad_dir = cli_root / "gl-bad"
        for d in (gh_good_dir, gh_bad_dir, gl_good_dir, gl_bad_dir):
            d.mkdir()

        _write_cli_file(
            gh_good_dir,
            "gh_merged.json",
            json.dumps(
                {
                    "nodes": cli_gh_merged_nodes,
                    "pages": {
                        "first": {"start": 0, "first": 50, "hasNext": True, "endCursor": "c2"},
                        "c2": {"start": 50, "first": 50, "hasNext": True, "endCursor": "c3"},
                        "c3": {"start": 100, "first": 50, "hasNext": False, "endCursor": None},
                    },
                }
            ),
        )
        _write_cli_file(
            gh_good_dir,
            "gh_open.json",
            json.dumps(
                {
                    "nodes": cli_gh_open_nodes,
                    "pages": {
                        "first": {"start": 0, "first": 50, "hasNext": True, "endCursor": "oc2"},
                        "oc2": {"start": 50, "first": 50, "hasNext": False, "endCursor": None},
                    },
                }
            ),
        )
        _write_cli_file(
            gh_bad_dir,
            "gh_open.json",
            json.dumps(
                {
                    "nodes": cli_gh_open_nodes[:50],
                    "pages": {"first": {"start": 0, "first": 50, "hasNext": True, "endCursor": None}},
                }
            ),
        )
        _write_cli_file(gl_good_dir, "gl_merged.json", json.dumps(cli_gl_merged_rows))
        _write_cli_file(gl_good_dir, "gl_opened.json", json.dumps(cli_gl_open_rows))
        _write_cli_file(gl_bad_dir, "gl_merged.json", json.dumps({"error": "not-a-list"}))
        _write_cli_file(gl_bad_dir, "gl_opened.json", json.dumps([]))
        _write_cli_file(cli_bin_dir, "gh", gh_stub_source)
        _write_cli_file(cli_bin_dir, "glab", glab_stub_source)

        cli_run_index = 0
        cli_last_requests: list[dict[str, object]] = []

        def run_cli(*cli_args: str, fixture_dir: Path = gh_good_dir) -> subprocess.CompletedProcess:
            nonlocal cli_run_index, cli_last_requests
            cli_run_index += 1
            log_file = cli_root / f"req-{cli_run_index}.jsonl"
            env = dict(os.environ)
            env["PATH"] = os.fspath(cli_bin_dir) + os.pathsep + env.get("PATH", "")
            env["FIXTURE_DIR"] = os.fspath(fixture_dir)
            env["STUB_LOG"] = os.fspath(log_file)
            proc = subprocess.run(
                [sys.executable, os.path.abspath(__file__), *cli_args],
                capture_output=True,
                text=True,
                timeout=60.0,
                env=env,
                check=False,
            )
            cli_last_requests = []
            if log_file.exists():
                cli_last_requests = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            return proc

        def run_cli_json(*cli_args: str, fixture_dir: Path = gh_good_dir) -> dict[str, Any]:
            proc = run_cli(*cli_args, fixture_dir=fixture_dir)
            assert proc.returncode == 0, (
                f"CLI failed for args={cli_args!r}: exit={proc.returncode} "
                f"stderr={proc.stderr!r} stdout={proc.stdout!r}"
            )
            payload = json.loads(proc.stdout)
            assert isinstance(payload, dict), f"CLI stdout is not a JSON object for {cli_args!r}: {payload!r}"
            return payload

        gh_repo_args = ("--provider", "github", "--repo", "acme/app")
        gl_args = ("--provider", "gitlab", "--host", "gitlab.example.com", "--project", "group/proj")

        gh_merged_cli = run_cli_json(*gh_repo_args, "--state", "merged")
        gh_merged_coverage = gh_merged_cli["coverage"]
        assert gh_merged_coverage["total_scanned"] == 101
        assert gh_merged_coverage["complete"] is True
        assert gh_merged_coverage["truncated_by_limit"] is False
        assert gh_merged_coverage["stopped_by_since"] is False
        assert sorted(t["number"] for t in gh_merged_cli["actionable_targets"]) == cli_gh_merged_expected
        assert len(gh_merged_cli["skipped_clean"]) == 80
        assert any(r.get("cursor") == "c2" for r in cli_last_requests), "GitHub merged must paginate to page two"
        checks_run += 1

        gh_lim_cli = run_cli_json(*gh_repo_args, "--state", "merged", "--limit", "20")
        gh_lim_coverage = gh_lim_cli["coverage"]
        assert gh_lim_coverage["total_scanned"] == 20
        assert gh_lim_coverage["truncated_by_limit"] is True
        assert gh_lim_coverage["complete"] is False
        assert len(gh_lim_cli["actionable_targets"]) == 11
        checks_run += 1

        gh_lim100_cli = run_cli_json(*gh_repo_args, "--state", "merged", "--limit", "100")
        gh_lim100_coverage = gh_lim100_cli["coverage"]
        assert gh_lim100_coverage["total_scanned"] == 100
        assert gh_lim100_coverage["truncated_by_limit"] is True
        assert gh_lim100_coverage["complete"] is False
        assert sorted(t["number"] for t in gh_lim100_cli["actionable_targets"]) == cli_gh_merged_expected
        checks_run += 1

        gh_since_cli = run_cli_json(*gh_repo_args, "--state", "merged", "--since", cli_since)
        gh_since_coverage = gh_since_cli["coverage"]
        assert gh_since_coverage["total_scanned"] == 60
        assert gh_since_coverage["stopped_by_since"] is True
        assert gh_since_coverage["complete"] is True
        assert gh_since_coverage["truncated_by_limit"] is False
        assert sorted(t["number"] for t in gh_since_cli["actionable_targets"]) == cli_gh_merged_expected
        checks_run += 1

        gh_author_cli = run_cli_json(*gh_repo_args, "--state", "merged", "--author", "dave")
        assert gh_author_cli["coverage"]["total_scanned"] == 101
        assert sorted(t["number"] for t in gh_author_cli["actionable_targets"]) == [1001, 1002, 1003, 1004, 1005]
        gh_base_cli = run_cli_json(*gh_repo_args, "--state", "merged", "--base", "release")
        assert gh_base_cli["coverage"]["total_scanned"] == 101
        assert sorted(t["number"] for t in gh_base_cli["actionable_targets"]) == list(range(1001, 1011))
        checks_run += 1

        gh_open_cli = run_cli_json(
            *gh_repo_args,
            "--state", "open",
            "--include-all-open",
            "--trust-head", f"3102:{cli_sha_trusted}",
            "--trust-head", f"3104:{cli_sha_stale}",
        )
        gh_open_coverage = gh_open_cli["coverage"]
        assert gh_open_coverage["total_scanned"] == 60
        assert gh_open_coverage["complete"] is True
        assert [t["number"] for t in gh_open_cli["actionable_targets"]] == [3102]
        trusted_target = gh_open_cli["actionable_targets"][0]
        assert trusted_target["head_trust"] == "explicit_head_trusted"
        assert trusted_target["sandbox_required"] is False
        gh_skipped_ids = {t["number"] for t in gh_open_cli["skipped_untrusted_heads"]}
        assert {3101, 3103, 3104} <= gh_skipped_ids
        assert len(gh_skipped_ids) == len(cli_gh_open_untrusted_ids)
        assert any(r.get("cursor") == "oc2" for r in cli_last_requests), "GitHub open must reach the later page"
        checks_run += 1

        gh_open_sb_cli = run_cli_json(
            *gh_repo_args,
            "--state", "open",
            "--include-all-open",
            "--sandboxed",
            "--trust-head", f"3102:{cli_sha_trusted}",
            "--trust-head", f"3104:{cli_sha_stale}",
        )
        assert gh_open_sb_cli["coverage"]["total_scanned"] == 60
        assert gh_open_sb_cli["coverage"]["complete"] is True
        assert [t["number"] for t in gh_open_sb_cli["skipped_drafts"]] == [3101]
        assert [t["number"] for t in gh_open_sb_cli["skipped_untrusted_heads"]] == [3103]
        gh_sb_by_id = {t["number"]: t for t in gh_open_sb_cli["actionable_targets"]}
        assert gh_sb_by_id[3102]["head_trust"] == "explicit_head_trusted"
        assert gh_sb_by_id[3104]["head_trust"] == "sandbox_required"
        assert gh_sb_by_id[3104]["untrusted_reason"] == "untrusted_same_repo_head"
        assert sorted(gh_sb_by_id) == sorted((cli_gh_open_untrusted_ids - {3101, 3103}) | {3102})
        checks_run += 1

        gh_bad_cli = run_cli(*gh_repo_args, "--state", "open", fixture_dir=gh_bad_dir)
        assert gh_bad_cli.returncode == 1, f"missing endCursor must fail: {gh_bad_cli.stdout!r}"
        gh_bad_payload = json.loads(gh_bad_cli.stderr)
        assert gh_bad_payload["error"] == "incomplete_fetch", f"unexpected error payload: {gh_bad_payload!r}"
        checks_run += 1

        gl_merged_cli = run_cli_json(*gl_args, "--state", "merged", fixture_dir=gl_good_dir)
        gl_merged_coverage = gl_merged_cli["coverage"]
        assert gl_merged_coverage["total_scanned"] == 151
        assert gl_merged_coverage["complete"] is True
        assert gl_merged_coverage["truncated_by_limit"] is False
        assert sorted(t["iid"] for t in gl_merged_cli["actionable_targets"]) == cli_gl_merged_expected
        assert len(gl_merged_cli["skipped_clean"]) == 130
        assert any(r.get("page") == 2 for r in cli_last_requests), "GitLab merged must fetch page two"
        checks_run += 1

        gl_lim_cli = run_cli_json(*gl_args, "--state", "merged", "--limit", "20", fixture_dir=gl_good_dir)
        gl_lim_coverage = gl_lim_cli["coverage"]
        assert gl_lim_coverage["total_scanned"] == 20
        assert gl_lim_coverage["truncated_by_limit"] is True
        assert gl_lim_coverage["complete"] is False
        assert len(gl_lim_cli["actionable_targets"]) == 11
        checks_run += 1

        gl_lim100_cli = run_cli_json(*gl_args, "--state", "merged", "--limit", "100", fixture_dir=gl_good_dir)
        gl_lim100_coverage = gl_lim100_cli["coverage"]
        assert gl_lim100_coverage["total_scanned"] == 100
        assert gl_lim100_coverage["truncated_by_limit"] is True
        assert gl_lim100_coverage["complete"] is False
        checks_run += 1

        gl_since_cli = run_cli_json(*gl_args, "--state", "merged", "--since", cli_since, fixture_dir=gl_good_dir)
        gl_since_coverage = gl_since_cli["coverage"]
        assert gl_since_coverage["total_scanned"] == 110
        assert gl_since_coverage["stopped_by_since"] is True
        assert gl_since_coverage["complete"] is True
        assert len(gl_since_cli["actionable_targets"]) == 21
        checks_run += 1

        gl_author_cli = run_cli_json(*gl_args, "--state", "merged", "--author", "dave", fixture_dir=gl_good_dir)
        assert gl_author_cli["coverage"]["total_scanned"] == 151
        assert sorted(t["iid"] for t in gl_author_cli["actionable_targets"]) == [3001, 3002, 3003, 3004, 3005]
        gl_base_cli = run_cli_json(*gl_args, "--state", "merged", "--base", "release", fixture_dir=gl_good_dir)
        assert gl_base_cli["coverage"]["total_scanned"] == 151
        assert sorted(t["iid"] for t in gl_base_cli["actionable_targets"]) == list(range(3001, 3011))
        checks_run += 1

        gl_open_cli = run_cli_json(
            *gl_args,
            "--state", "open",
            "--include-all-open",
            "--trust-head", f"4102:{cli_sha_trusted}",
            "--trust-head", f"4104:{cli_sha_stale}",
            fixture_dir=gl_good_dir,
        )
        gl_open_coverage = gl_open_cli["coverage"]
        assert gl_open_coverage["total_scanned"] == 110
        assert gl_open_coverage["complete"] is True
        assert [t["iid"] for t in gl_open_cli["actionable_targets"]] == [4102]
        gl_skipped_ids = {t["iid"] for t in gl_open_cli["skipped_untrusted_heads"]}
        assert {4101, 4103, 4104} <= gl_skipped_ids
        assert len(gl_skipped_ids) == 109
        assert any(r.get("page") == 2 for r in cli_last_requests), "GitLab open must fetch page two"
        checks_run += 1

        gl_open_sb_cli = run_cli_json(
            *gl_args,
            "--state", "open",
            "--include-all-open",
            "--sandboxed",
            "--trust-head", f"4102:{cli_sha_trusted}",
            "--trust-head", f"4104:{cli_sha_stale}",
            fixture_dir=gl_good_dir,
        )
        assert gl_open_sb_cli["coverage"]["total_scanned"] == 110
        assert gl_open_sb_cli["coverage"]["complete"] is True
        assert [t["iid"] for t in gl_open_sb_cli["skipped_drafts"]] == [4101]
        assert [t["iid"] for t in gl_open_sb_cli["skipped_untrusted_heads"]] == [4103]
        gl_sb_by_id = {t["iid"]: t for t in gl_open_sb_cli["actionable_targets"]}
        assert gl_sb_by_id[4102]["head_trust"] == "explicit_head_trusted"
        assert gl_sb_by_id[4104]["head_trust"] == "sandbox_required"
        assert gl_sb_by_id[4104]["untrusted_reason"] == "untrusted_same_repo_head"
        assert len(gl_sb_by_id) == 108
        checks_run += 1

        gl_bad_cli = run_cli(*gl_args, "--state", "merged", fixture_dir=gl_bad_dir)
        assert gl_bad_cli.returncode == 1, f"non-list page must fail: {gl_bad_cli.stdout!r}"
        gl_bad_payload = json.loads(gl_bad_cli.stderr)
        assert gl_bad_payload["error"] == "malformed_payload", f"unexpected error payload: {gl_bad_payload!r}"
        checks_run += 1

        gh_usage_cases: list[tuple[str, ...]] = [
            ("--limit", "-1"),
            ("--limit", "abc"),
            ("--since", "not-a-date"),
            ("--include-all-open",),
            ("--include-forks",),
            ("--trust-head", "bad"),
        ]
        for case in gh_usage_cases:
            argv = list(gh_repo_args) + ["--state", "merged"] + list(case)
            proc = run_cli(*argv)
            assert proc.returncode == 1, f"{argv} must exit 1, got {proc.returncode}: {proc.stdout!r}"
            payload = json.loads(proc.stderr)
            assert payload["error"] == "usage", f"{argv} unexpected payload: {payload!r}"
        proc = run_cli(*gh_repo_args, "--state", "merged", "--trust-head", f"1:{cli_sha_trusted}")
        assert proc.returncode == 1
        assert json.loads(proc.stderr)["error"] == "usage"
        proc = run_cli("--state", "open")
        assert proc.returncode == 2
        checks_run += 1
    print(f"PASS: list-pr-targets self-check passed ({checks_run} adversarial test groups)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Auto-fetch open or merged PR/MR targets and build stacked/parallel execution waves")
    parser.add_argument("--provider", choices=("github", "gitlab"), help="Forge provider")
    parser.add_argument("--state", choices=("open", "merged"), help="PR/MR lifecycle state to fetch")
    parser.add_argument("--repo", help="GitHub OWNER/REPO (defaults to current repository checkout)")
    parser.add_argument("--host", help="GitLab bare hostname (required for --provider gitlab)")
    parser.add_argument("--project", help="GitLab GROUP/PROJECT path (required for --provider gitlab)")
    parser.add_argument("--limit", help="Max records to scan (default 0/all for open and merged)")
    parser.add_argument("--since", help="Only scan targets updated at or after ISO-8601 timestamp (timezone required)")
    parser.add_argument("--base", help="Filter by target base branch")
    parser.add_argument("--author", help="Filter by author login/username (case-insensitive)")
    parser.add_argument("--include-drafts", action="store_true", help="Include draft PRs/MRs instead of moving to skipped_drafts")
    parser.add_argument("--include-all-open", action="store_true", help="Keep feedback-free open PRs/MRs in actionable_targets and execution_waves for CI watch")
    parser.add_argument("--sandboxed", action="store_true", help="Mark execution environment as a credential-free, network-denied process sandbox for open head execution")
    parser.add_argument("--include-forks", action="store_true", help="Include cross-repository fork PRs/MRs (requires --state open and --sandboxed)")
    parser.add_argument("--trust-head", action="append", metavar="ID:FULL_HEX_SHA", help="Explicitly trust one open same-repository PR/MR at its exact 40- or 64-hex head SHA (repeatable)")
    parser.add_argument("--timeout", default=DEFAULT_TIMEOUT_S, help=f"Subprocess timeout seconds (default {DEFAULT_TIMEOUT_S:g})")
    parser.add_argument("--self-check", action="store_true", help="Run offline adversarial invariants and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_check:
        try:
            return run_self_check()
        except (AssertionError, HelperError) as err:
            print(f"FAIL: {err}", file=sys.stderr)
            return 1

    if not args.provider or not args.state:
        emit_error(HelperError("usage", "--provider and --state are required unless --self-check is passed"))
        return 2

    try:
        limit = check_limit(args.limit)
        _, since_dt = check_since(args.since)
        base = check_optional_filter(args.base, "base")
        author = check_optional_filter(args.author, "author")
        include_all_open = check_include_all_open(args.include_all_open, args.state)
        sandboxed, include_forks = check_sandbox_and_forks(args.sandboxed, args.include_forks, args.state)
        trusted_heads = parse_trusted_heads(args.trust_head, args.state)
        timeout_s = check_timeout(args.timeout)

        if args.provider == "github":
            repo_slug = resolve_github_repo(args.repo, timeout_s)
            result = fetch_github_targets(
                repo_slug,
                args.state,
                limit,
                since_dt,
                base,
                author,
                args.include_drafts,
                timeout_s,
                include_all_open=include_all_open,
                sandboxed=sandboxed,
                include_forks=include_forks,
                trusted_heads=trusted_heads,
            )
        else:
            host = check_host(args.host)
            project = check_project(args.project)
            result = fetch_gitlab_targets(
                host,
                project,
                args.state,
                limit,
                since_dt,
                base,
                author,
                args.include_drafts,
                timeout_s,
                include_all_open=include_all_open,
                sandboxed=sandboxed,
                include_forks=include_forks,
                trusted_heads=trusted_heads,
            )
        print(json.dumps(result, indent=2, sort_keys=True))
    except HelperError as err:
        emit_error(err, {"provider": args.provider, "state": args.state})
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
