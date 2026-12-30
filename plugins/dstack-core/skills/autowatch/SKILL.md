---
name: autowatch
description: 'Use when the user asks for autonomous end-to-end work from request to an open PR or MR, or asks to watch and iteratively or continuously resolve PR comments, PR CIs, PR conflicts, and Main CI across one PR, a GitHub stack named by a stack URL or stack:N, all open PRs, a repository, or a bare or unqualified watch request defaulting to all open PRs/MRs in the selected repository, or names autoresolve, full loop, all gates, slow ci, slow build, slow tests, or drift to inspect all eight gates in parallel on the pinned candidate. Not for resolving feedback on open PRs in repeated waves without a watch request: use review-fix-loop. Not for step-by-step supervised work.'
---

# Autowatch

Run autonomous end-to-end delivery to an open PR/MR, or watch and repair open PRs/MRs, bounded GitHub stacks, or named Main CI within a finite deadline. Never merge, enqueue, enable auto-merge, force-push, or push to default or protected refs.

## Invocation and tokens

Strip `/skill:<name>` routing hints and parse control tokens first; print `subject: <what> (<how found>)` as line 1 (or stop with `autowatch needs a request, a plan path, or a verified repository for the default all-open watch.` when no subject or verified repository resolves):

| Token | Effect |
|---|---|
| `deadline:<duration>` | Required finite overall expiry before any explicit watch dispatches |
| `budget:<n>` | Max watch ticks/cycles within `deadline` |
| `continuous` | Keep watching across clean ticks within `deadline` (stays inside frozen stack or named set when bounded) |
| `interval:<sec>` | Wake interval passed to `review-fix-loop` (never shell `sleep`) |
| `width:<n>` | Max concurrent isolated worktree lanes (caps concurrency only, never discovery coverage) |
| `parallel` / `parallel:open` | Default concurrent open-PR/MR watch in the verified repository |
| `include-merged` + `limit:<N>` / `since:<ISO-8601>` | Bounded `parallel:merged` follow-up lane (requires positive `limit` and/or timezone-bearing `since`; rejected with stack scope) |
| `autoresolve` / `full loop` / `all gates` / `slow ci` / `slow build` / `slow tests` / `drift` | Run all eight gates in parallel on the pinned candidate |

## Authority and provider pacing

Load `references/routine-writes.md` before any hosted write. Delivery and watch-repair requests authorize in-scope routine writes (fast-forward push to verified non-default, unprotected feature or `ci-fix/<default>-<short-sha>` refs, PR/MR create/update, and reply-then-resolve after live-head and reply read-backs). `check`, local-only, and read-only requests perform zero remote writes (missing scope; never prompt to cure it). Host denials keep the verified commit local and report cause and owner (missing permission). External assessments require explicit approval.

Before each provider call, pass the prior response metadata to `python3 scripts/provider_pacing.py` (offline check: `--self-check`). Serialize calls per host, space GitHub mutations by >= 1s (60s on secondary throttle without `Retry-After`), never busy-poll, and halt all writes to a host on 401, bare/unexplained 403, 429, or abuse signals. Read back uncertain writes before retrying.

## Routing

- End-to-end build/fix: plan route verifies plan readiness (or runs planning once if absent) and implements via its owning skill; defect route diagnoses and repairs root cause; unsettled judgments run `decide` first. Simplify non-trivial diffs (>10 lines, non-docs).
- Independent diff review: dispatch a new read-only reviewer with the branch diff, plan (if any), and cited source paths only. Retry once with a new read-only reviewer on failure; if the reviewer fails or is unavailable, record `not run` and block the dependent verdict. Never self-review. Apply eligible fixes and record unapplied residuals durably in the PR/MR body or `DONE` report. Capture learnings via non-interactive `compound` only when explicitly granted.
- Stack watch (`stack:N` or stack URL): reject `include-merged` / `parallel:merged`. Discover via `python3 scripts/list-pr-targets.py --provider github --state open --stack <url-or-N> [--repo OWNER/REPO] --include-drafts --include-all-open`, freeze ordered `stack.members` and `stack.base_ref` trunk, refresh the same selector each wake, order parents before children, and delegate one member per cycle to `watch-and-repair-pr` with its bound snapshot.
- Single PR/MR, named set, or default all-open sweep: discover open targets via `python3 scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open` (complete pagination; untrusted forks and unpinned contributor heads stay in `skipped_untrusted_heads` unless covered by `--trust-head ID:FULL_HEX_SHA` on same-repo heads or a credential-free, network-denied sandbox `--sandboxed` [`--include-forks` for forks]). If an assigned target is already `MERGED` or merges mid-run, apply `After a merge` in `references/routine-writes.md`.
- Main CI (only when explicitly named): inspect every tick via `python3 scripts/inspect_branch_ci.py --provider <github|gitlab> --json`; on `failed`, reuse eligible `existing_ci_fix_prs`/`mrs` or branch `ci-fix/<default>-<short-sha>` in an isolated worktree, fix via `ci-fix`, push fast-forward, and open a 1:1 fix PR/MR.

## Publication, watch loop, and gates

Publish via `commit-push-pr` (`no-pull-request` for push-only, full mode for PR/MR delivery; with no `origin`, finish local commits and report the missing remote without claiming `DONE`). Once open PRs/MRs exist, schedule single-tick cycles via `review-fix-loop` -> `watch-and-repair-pr` with the explicit overall `deadline`.

| Gate | Owner / check | Action |
|---|---|---|
| Review comments | `grill-core` (`references/pr-mr-feedback.md`, `references/parallel-pr-resolve.md`) | Repair in isolated worktree, verify, push, reply with SHA, resolve after read-back |
| Target conflicts / `BEHIND` | `resolve-merge-conflicts` (`git merge --no-commit --no-ff origin/<base>`) | Additive merge in isolated worktree (never rebase/force-push), regenerate lockfiles safely, verify, fast-forward push |
| CI failures | `ci-fix` (`scripts/inspect_pr_checks.py`, `scripts/inspect_mr_checks.py`, `scripts/inspect_branch_ci.py`) | Root-cause fix (never rerun-as-fix or `pull_request_target`), local proof, fast-forward push |
| Slow CI / build / tests | `reduce-ci-time`, `reduce-compile-time`, `reduce-testing-time` | Measured critical-path win against repo baseline (never delete tests or invent thresholds) |
| Drifts | `drift-detect`, `sync-docs`, `docs-practices` (`references/drift.md`) | Classify five-field drift and apply safe doc/contract syncs |
| Protection & merge queue | Read-only GraphQL `mergeQueueEntry` / GitLab `merge_trains` | Report `blocked-with-owner` or queue/train IDs; never push to queued heads or enqueue |

## Output

Report `subject`, route, active gates, per-target head/base SHAs, local checks, confirmed remote receipts (commits, PR/MR URLs, replies, resolutions), skipped untrusted heads, open residuals with owners, and terminal status (`DONE`, `blocked-with-owner`, `awaiting-external`, or missing-scope/permission local completion).
