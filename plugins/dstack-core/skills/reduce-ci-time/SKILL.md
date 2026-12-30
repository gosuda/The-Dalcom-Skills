---
name: reduce-ci-time
description: 'Use when CI wall time, queue wait, or build minutes are too high and the pipeline needs measured tuning or a contract-first rebuild, or when auditing workflow capacity, duplication, runner compatibility, and required-check safety (mode: audit-only). Not for a red run needing repair: use ci-fix. Not for authoring a pipeline or its gates: use ci-cd.'
---

# Cut CI time from the merge contract

Shorten CI wall time, queue wait, and build minutes from the real merge/release contract, or run a strict read-only capacity and safety audit (`mode: audit-only` via `references/audit-only.md`). Edits workflow and build scripts locally (VCS rollback; zero unasked remote/credential/paid mutations). Red runs route to `ci-fix`; new pipelines route to `ci-cd`.

## Procedure

1. Contract & baseline: derive required/optional/observational verdicts from branch protection, release gates, and real merge-blocking failures. Measure provider job/step timestamps (`gh run view --json jobs` / GitHub jobs API; GitLab jobs API): queue wait + execution time, per-job/step tables, time to first actionable signal, critical path, and waste signals (`>1.5x` redundant PR runs, `<70%` cache hit rate, paid `>=8 vCPU` sleep/soak loops, `>15%` cancelled/repeat waste).
2. Classify & gate boundaries: mark every workflow, job, matrix cell, and step `Essential` (naming its contract item) or `Residue`. Interior layout/cache/sharding/fail-fast moves need no ask; require explicit per-surface human yes/no before altering required/protected checks, release/deploy/migration jobs, security/compliance scans, secrets/permissions/runners, or dynamically unresolved workflows.
3. Tune or rebuild: tune bounded bottlenecks in place (lockfile-keyed dep caches, input-keyed build caches, job-level path `if` filters keeping required checks reported, quota-aware fan-out, duration-balanced test sharding, fail-fast lint/type ordering, single-build artifact handoff with hard-fail download, `${{ github.workflow }}-${{ github.ref }}` / `interruptible: true` concurrency cancellation excluding deploys, pinned prebuilt tools), or rebuild the job graph atomically from the contract when serial chains/duplicate builds/dead matrices dominate (zero legacy compatibility pipelines).
4. Prove parity & delta: verify every essential gate catches a planted failure on the named step (with clean control when provider attribution is ambiguous; restore green baseline if parity cannot be proved) and verify measured whole-run wall-time/queue/minute gains on comparable runs, reverting any non-improving move.
