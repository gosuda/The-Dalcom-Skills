---
name: ci-fix
description: 'Use when "CI is red", "fix the checks", or "make CI green" on a PR, branch, or default branch (Main CI), one check needs classifying, or a bounded sweep runs. Not for deploys, credentials, or rerun-as-fix. Non-CI bugs: use grill-core.'
---

# CI fix

Repair (`fix`, default), diagnose read-only (`classify`), or run a bounded proposal sweep (`sweep`) on red PR, MR, branch, stack, or Main CI checks. Never widen workflow `permissions:`, add `pull_request_target`, or treat reruns as fixes. Route merge conflicts to `resolve-merge-conflicts` and non-CI bugs to `grill-core`.

## 1. Scope, auth, and pinned evidence

Bind forge from verified URL/remote (`GH_PAGER=cat gh` vs `glab --hostname <HOST>`); missing auth blocks `fix`/`sweep` upfront (`classify` runs offline and notes it, never logging tokens).
- Unqualified hosted sweep: `python3 scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open` (`--repo OWNER/REPO` or `--host HOST --project GROUP/PROJECT`), run parent-first `execution_waves` in isolated worktrees serialized per host, and keep forks/unpinned contributor heads read-only unless `--trust-head ID:FULL_HEX_SHA` or credential-free, network-denied `--sandboxed` (`+ --include-forks`). Never add Main CI implicitly.
- Explicit GitHub stack (`stack:N`, `PR Stack N`, or stack URL, checked 2026-12-18): read `repos/OWNER/REPO/stacks/N` (or single paged `?pull_request=P`), enforce same-repo linear `base.ref == parent head.ref` chain, read workflow policy on `.base.ref` trunk, pin active `head.sha`, and separate inherited parent failures from child failures.
- Head vs queue/train/branch evidence: keep PR/MR head checks (`inspect_pr_checks.py` / `inspect_mr_checks.py`: `0` green, `1` failed/unavailable, `2` pending/skipped/unrelated) separate from GitHub `merge_group`, GitLab `merged_result`/`merge_train` (`CI_MERGE_REQUEST_EVENT_TYPE`, `merge_trains/merge_requests/:iid`), and disposable `git merge-tree` rehearsals (never push temp refs or enqueue/merge). Inspect Main/branch CI via `python3 scripts/inspect_branch_ci.py --provider <github|gitlab> [--branch <b>] [--head-sha <sha>] --json` (live `ls-remote --symref`, canceled required sibling = `failed`, separating eligible `existing_ci_fix_*`). Cite check name, URL, run/job/step, and real log snippet (`log_pending`/`log_unavailable`).

## 2. Modes

- `classify` (read-only): correlate diff vs CI history; emit one class (`regression`, `flake/watch`, `infrastructure`, `configuration`, `policy/absent-CI`, `human escalation`), owner, 1-sentence action, plus a no-edit fix plan when an open PR/MR is authenticated and idle.
- `fix`: mark downstream cascade failures `blocked-by-dependency`, repair root causes deterministically (eliminating test nondeterminism; interactive prompts before local edits, autonomous edits locally without widening publication), verify local check equivalents exit `0`, and return `local-fix-ready` if unpublished (or run `After a merge` in `references/routine-writes.md` on mid-run merges).
  When publication/hosted repair is requested: load `references/routine-writes.md`; prove unique identical fetch/push `origin` URLs with standard refspecs (`<verified-push-url>`); fetch/pin remote tip (`ci-fix/<default>-<short-sha>` or eligible `ci-fix` branch for Main CI; `ci-fix/<branch>` or PR head); `git add -- <paths>` and commit `fix: resolve CI failure in <job-name>`; re-verify actor, unprotected non-default ref, and unchanged `ls-remote` tip; fast-forward `git push <verified-push-url> <pinned-oid>:refs/heads/<repair-branch>` (no `-u`/force) and confirm via `ls-remote` (`push-confirmed` stops on push-only). Create/edit PR/MR via `--body-file`/`--description-file` only if requested (duplicate scan, gated uploads/transitions, full read-back). Watch checks only if requested (`gh run rerun --failed` requires confirmed flake/infra + human approval + write access; never retry GitLab pipelines).
- `sweep`: per tick up to cap, reproduce one red check in an isolated worktree at CI base SHA, prove minimal root fix with zero regressions, and return proposal (`reproduced`, `non-actionable`, `blocked`) with zero remote writes.
