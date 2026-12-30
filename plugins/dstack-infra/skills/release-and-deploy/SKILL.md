---
name: release-and-deploy
description: 'Use when shipping a merged or ready change to running users: release gating, publishing or deploying through the repository mechanism, live verification of the destination, and rollback. Not for authoring pipeline config: use ci-cd. Not for gating an open pull request queue: use gate-and-merge. Not for release notes: use developer-release-communication.'
---

# Release and deploy

Ship a merged or ready candidate through the repository's documented release/deploy mechanism, verify the live consumer surface by authoritative read-back, and roll back on failure. Route pipeline authoring to `ci-cd`, PR queue landing to `gate-and-merge`, and release notes to `developer-release-communication`. Never print secrets, weaken checks, move/delete public tags, force-push, or enqueue/auto-merge here.

## Authority

- Routine (when requested and verified): fast-forward pushes to non-default, non-release-base, unprotected feature branches and opening/updating PRs/MRs (including opening a revert PR/MR).
- Separately gated (require exact current-turn preview of actor, target, SHA/version/digest, command, blast radius, and rollback command + explicit human `yes`; voided by silence, timeout, or SHA drift): merging onto a release base, pushing tags, creating releases, publishing packages, promoting deploy stages, shifting traffic, yanking/deprecating, or executing a rollback.

## Workflow

1. Bind candidate, destination, and baseline: record exact candidate SHA (or contiguous bottom-up verified stack prefix), version/tag, repo release command, target host/environment/authenticated CLI actor, and live baseline version/digest plus exact restore/yank/takedown command (stop on ambiguity).
2. Pass release gate: run full build, tests, target-matrix packaging/checksums, migration backward-compatibility check, and read-only target secret/env presence check (`gh secret/variable list` or platform equivalent) on the exact candidate SHA. Require a non-author `PASS` user-surface verdict exercising the real CLI/API/UI/package (if SHA moved only for docs/tests/version bump, verify `git patch-id` and reproducible build equivalence; otherwise require a fresh verdict).
3. Preview and execute one stage at a time: obtain current-turn approval for the next gated act, re-verify SHA/inputs have not drifted, and execute one stage or canary step without touching in-flight queued refs or release config (read remote state before retrying any uncertain command).
4. Verify live consumer surface: confirm delivery via authoritative read-back (forge merged state on release base + tag assets/checksums, distinct from `enqueued`/train/rehearsal states; registry resolution + checksum + isolated out-of-tree install/smoke run and signature check for packages/CLIs; live service revision/digest + health/smoke endpoint + error/latency window). Stop as `blocked` if read-back is unreachable.
5. Roll back on live failure: halt promotion immediately, capture live revision/logs/metrics, preview the exact rollback (redeploy/shift traffic to baseline, approve landing of a revert PR, or yank/deprecate immutable package), execute on approval, and read back restored baseline health.

## Output

Report candidate SHA/version/digest, destination, preflight and non-author user-surface verdicts, routine and approved gated receipts, live consumer read-back and health observations, rollback baseline (and rollback receipts if triggered), and terminal status (`shipped`, `rolled-back`, `stopped-at-verified-unit`, or `blocked`).
