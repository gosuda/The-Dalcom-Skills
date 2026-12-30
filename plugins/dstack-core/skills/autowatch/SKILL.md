---
name: autowatch
description: 'Use when the user asks for autonomous end-to-end work from request to an open PR or MR, or asks to watch and iteratively or continuously resolve PR comments, PR CIs, PR conflicts, and Main CI across one PR, a GitHub stack named by a stack URL or stack:N, all open PRs, a repository, or a bare or unqualified watch request defaulting to all open PRs/MRs in the selected repository, or names autoresolve, full loop, all gates, slow ci, slow build, slow tests, or drift to inspect all eight gates in parallel on the pinned candidate. Not for resolving feedback on open PRs in repeated waves without a watch request: use review-fix-loop. Not for step-by-step supervised work.'
---

# Autowatch

Orchestrate end-to-end delivery to an open PR/MR or deadline-bounded watch-and-repair across single PRs/MRs, native GitHub stacks, named sets, all open PRs/MRs, Main CI, or all eight gates. Never merges, enqueues, enables auto-merge, force-pushes, or targets main/default/protected refs.

## 1. Tokens, authority, and pacing

Strip control tokens (`budget:<n>`, required finite `deadline:<duration>`, `continuous`, `interval:<sec>`, worker-only `width:<n>`, `parallel`/`parallel:open`, `include-merged` [requires positive `limit:<N>` and/or TZ-bearing `since:<ISO-8601>`; rejected with stack scope before host contact], eight-gate triggers `autoresolve`/`full loop`/`all gates`/`slow ci`/`slow build`/`slow tests`/`drift`) and `/skill:<name>`. Print `subject: <what> (<how found>)` first, or stop with `autowatch needs a request, a plan path, or a verified repository for the default all-open watch.` Require finite `deadline:<duration>` before watching; stop at expiry without claiming clean.

Load `references/routine-writes.md` before hosted writes: delivery/watch-repair requests authorize verified fast-forward feature pushes, PR/MR create/edit, and read-back-ordered push -> reply -> resolve (`After a merge` reconciles mid-run merges via 1:1 follow-up); local/read-only/`check` requests and remotes grant zero writes. Separate `missing scope` (unrequested; finish local, report unperformed write) from `missing permission` (host refusal; keep local candidate, name cause/owner, continue siblings). Gate scope changes, unmigrated external consumer breaks, destructive/paid/credential ops, new forks, releases/deploys, landing/queueing, and new issues/reviews. External assessments require approval.

Pipe provider responses through `python3 scripts/provider_pacing.py`; serialize per host (`>=1s` between GitHub mutations; `>=60s` secondary throttle; never shell `sleep`). Halt all writes on 401; halt host writes on 429/rate-limit/abuse/bare 403 (never treating bare 403 as push-only denial) and read back uncertain writes before retry.

## 2. Routing and isolated lanes

- Delivery: ready plan -> `autopilot`/owner; bug -> `grill-core`; fork -> `decide`; vague product shape -> `askme`/`autoplan`; non-code -> owning skill. Simplify non-trivial diffs, then run cold review before shipping. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Commit fixes, record residuals, run `compound` non-interactively only if granted, and publish via `commit-push-pr`.
- Stack watch (`https://github.com/OWNER/REPO/stack/N` or `stack:N`, checked 2026-12-18): `scripts/list-pr-targets.py --provider github --state open --stack <...> --include-drafts --include-all-open`; freeze ordered members + `stack.base_ref`, refresh only that stack selector, skip merged/closed positions, run `execution_waves` parent-first, and pass bound snapshots to single-tick `watch-and-repair-pr`.
- Sweeps (`scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open`, separate bounded `--state merged`, optional named Main CI `scripts/inspect_branch_ci.py --json`): one worktree per mutating lane; keep forks/unpinned contributor heads in `skipped_untrusted_heads` (`blocked-with-owner`) unless `--trust-head ID:FULL_HEX_SHA` or credential-free, network-denied `--sandboxed` (`+ --include-forks`).

## 3. Eight gates, convergence, and close-out

Schedule watches via `review-fix-loop` under the overall expiry (each open-head tick uses `watch-and-repair-pr`, feedback before CI):
1. Comments -> `grill-core`, push -> reply (with SHA) -> resolve.
2. Conflicts / `BEHIND` -> additive `git merge --no-commit --no-ff origin/<base>` (`resolve-merge-conflicts`), verify, unchanged-head check, fast-forward push.
3. PR CI -> `ci-fix` (`inspect_pr_checks.py` / `inspect_mr_checks.py`), root fix (no rerun-as-fix, permission widening, or `pull_request_target`).
4. Named Main CI -> `inspect_branch_ci.py`, reuse `existing_ci_fix_*` or open 1:1 `ci-fix/<default>-<short-sha>` PR/MR.
5. Slow CI/build/tests -> `reduce-ci-time`, `reduce-compile-time`, `reduce-testing-time` against project baselines (never drop tests or invent thresholds).
6. Drifts -> `drift-detect`, `sync-docs`, `docs-practices`, `references/drift.md`.
7. Protection & queue/train -> read-only (`mergeQueueEntry`/`merge-async`, `merge_trains`, disposable `git merge-tree`; never push queued heads or enqueue).

Fingerprint failed attempts by `(target, base, tree_oid, normalized_cause)` (never patch ID; idle wakes add none); halt repeats as `non-converged` (`blocked-with-owner`). Close with `DONE` (URL/unmet destination, watch verdict, CI, receipts or scope/permission splits, residuals, learning) or exact halt reason.
