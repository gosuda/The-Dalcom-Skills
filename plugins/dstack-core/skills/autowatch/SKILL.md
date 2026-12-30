---
name: autowatch
description: 'Use when the user asks for autonomous end-to-end work from request to an open PR or MR, or asks to watch and iteratively or continuously resolve PR comments, PR CIs, PR conflicts, and Main CI across one PR, a GitHub stack named by a stack URL or stack:N, all open PRs, a repository, or a bare or unqualified watch request defaulting to all open PRs/MRs in the selected repository, or names autoresolve, full loop, all gates, slow ci, slow build, slow tests, or drift to inspect all eight gates in parallel on the pinned candidate. Not for resolving feedback on open PRs in repeated waves without a watch request: use review-fix-loop. Not for step-by-step supervised work.'
---

# Autowatch

Orchestrate end-to-end delivery to an open PR/MR or deadline-bounded watch-and-repair across single PRs/MRs, native GitHub stacks, named sets, all open PRs/MRs, Main CI, or all eight gates. Never merges, enqueues, enables auto-merge, force-pushes, or pushes to main/default/protected refs.

## 1. Tokens, authority, and provider pacing

Strip control tokens (`budget:<n>`, required finite `deadline:<duration>`, `continuous`, `interval:<sec>`, concurrency-only `width:<n>`, `parallel`/`parallel:open`, `include-merged` requiring positive `limit:<N>` and/or timezone-bearing `since:<ISO-8601>` and rejected with stack scope before host contact, plus eight-gate triggers `autoresolve`/`full loop`/`all gates`/`slow ci`/`slow build`/`slow tests`/`drift`) and `/skill:<name>` hints. Print `subject: <what> (<how found>)` first, or stop with `autowatch needs a request, a plan path, or a verified repository for the default all-open watch.` Require a finite `deadline:<duration>` before dispatching any watch; stop at expiry without claiming clean.

Initial request fixes routine-write authority (load `references/routine-writes.md` before hosted writes): delivery and watch-repair requests authorize verified fast-forward feature pushes, PR/MR create/update, and read-back-ordered repair push -> reply -> resolve (`After a merge` reconciles mid-run merges via 1:1 follow-up). Local/read-only/`check` requests and configured remotes grant zero remote writes. Distinguish missing scope (unrequested write; finish local, name unperformed outcome) from missing permission (host refusal; keep local candidate, name confirmed cause/owner, continue other lanes). Ask only for scope changes, out-of-scope external consumer breaks, destructive/paid/credential actions, new forks, releases/deployments, landing/queueing, new issue/formal-review filings. External assessments require approval.

Pass each provider response through `python3 scripts/provider_pacing.py`; serialize per host (`>=1s` between GitHub mutations; `>=60s` on deadline-free GitHub secondary throttle; never shell `sleep`). On 401, halt all outward writes; on 429, rate limit, abuse, or bare/unexplained 403, halt all writes to that host (never reclassify bare 403 as push-only denial) and read back uncertain writes before retry.

## 2. Routing and isolated execution

- Delivery routes: ready plan -> `autopilot`/plan owner; bug report -> `grill-core`; unsettled fork -> `decide`; ambiguous product shape -> `askme`/`autoplan`; non-code ask -> owning skill. Simplify non-trivial diffs, then run cold diff review before shipping (For each independent review pass, dispatch a new read-only reviewer with only the artifact, rubric, and source paths (no author rationale or prior verdicts); never fork or resume, never self-review, and record `not run` if unavailable or failed after one retry.). Commit eligible fixes, record residuals durably, and run `compound` non-interactively only when explicitly granted. Publish via `commit-push-pr` (`no-pull-request` for push-only; `--body-file`/`--description-file` for PR/MR).
- Stack watch (`https://github.com/OWNER/REPO/stack/N` or `stack:N`, checked 2026-12-18): discover via `scripts/list-pr-targets.py --provider github --state open --stack <...> --include-drafts --include-all-open`; freeze ordered membership and trunk `stack.base_ref`, refresh only the same stack selector on wakes (never widening to all-open or Main CI), exclude merged/closed members at their frozen positions, schedule `execution_waves` parent-before-child, and pass bound snapshots to single-tick `watch-and-repair-pr`.
- Single-PR, named-set, or default all-open sweep (`scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open`, plus separate `--state merged` call when `include-merged` is validly bounded; optional named Main CI via `scripts/inspect_branch_ci.py --json`): isolate each mutating lane in its own git worktree; keep forks and unpinned contributor heads in `skipped_untrusted_heads` (read-only `blocked-with-owner`) unless `--trust-head ID:FULL_HEX_SHA` (same-repo) or `--sandboxed` (credential-free, network-denied sandbox; `--include-forks` for forks).

## 3. Eight-gate dispatch, convergence, and close-out

Delegate watch scheduling to `review-fix-loop` with the explicit overall expiry (each tick delegates one open-head cycle to `watch-and-repair-pr`; act on posted feedback before CI):
1. Review comments -> `grill-core` (`pr-mr-feedback.md` / `parallel-pr-resolve.md`), push -> reply (citing SHA) -> resolve.
2. Conflicts / clean `BEHIND` -> additive `git merge --no-commit --no-ff origin/<base>` (`resolve-merge-conflicts` on conflicts), local verification, unchanged-head check, fast-forward push (never host update-branch, rebase, or force-push).
3. PR CI -> `ci-fix` (`inspect_pr_checks.py` / `inspect_mr_checks.py`), root repair (no rerun-as-fix, no permission widening or `pull_request_target`).
4. Main CI (named scope only) -> `inspect_branch_ci.py`, reuse eligible `existing_ci_fix_*` or branch `ci-fix/<default>-<short-sha>` and open 1:1 fix PR/MR.
5. Slow CI / builds / tests -> `reduce-ci-time`, `reduce-compile-time`, `reduce-testing-time` against project targets/baselines (never invent thresholds or drop tests).
6. Drifts -> `drift-detect`, `sync-docs`, `docs-practices`, and `references/drift.md`.
7. Protection & merge queue/train -> read-only inspection (GitHub `mergeQueueEntry` / `merge-async`; GitLab `merge_trains`; `git merge-tree` local rehearsal for lowest eligible stack PR with linear ancestry; never push to queued heads or enqueue).

Key failed repair attempts by `(target, base, tree_oid, normalized_cause)` (never patch ID; idle/pending/readiness wakes add no fingerprint); stop recurring lanes as `non-converged` (`blocked-with-owner`). Close with `DONE` (URL or unmet remote destination, watch decision `mergeable`/`blocked-with-owner`/`handed-off`/`awaiting-external`/unwatched, CI state, receipts or missing-scope/permission classifications, residuals, learning outcome) or exact halt reason.
