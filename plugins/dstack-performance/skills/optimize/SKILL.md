---
name: optimize
description: 'Use when one named path or performance symptom needs a single measured fix. Not for applying work-removing, complexity-neutral changes without a benchmark campaign: use fastopt. Not for a full measured-floor campaign: use optimize-extremely.'
---

# Optimize

Fix one named performance symptom or bottleneck (latency, allocations, bundle weight, query plan, or frontend metric) with a single measured, behavior-preserving change, an in-authority regression guard, and an attempt ledger (local-only, VCS rollback, preserving user edits, zero automatic commits; route multi-lens floor campaigns to `optimize-extremely` and unmeasured work cuts to `fastopt`).

## Single-bottleneck baseline, one change, noise gate, and guard

1. Bind target, write surface, and repo-native verifier from the tree. Record release baseline under identical conditions (`metric`, `units`, `tool`, `input`, `run count`, `observed limiter`, `predeclared noise floor`, and `baseline spread = max - min`; use `small-set` label when scaled down, running full input once at close when feasible; use temporary isolated stage-disable experiments solely as restored attribution bounds; test adversarial max-size inputs on synchronous regex rewrites without truncating suffixes).
2. Pinpoint the exact bottleneck from profile/query-plan/heap/bundle evidence (`blocked` if baseline or code-level bottleneck is absent), loading matching shared references (`references/zero-copy-and-allocation.md`, `references/simd-vectorization.md`, `references/concurrency-design.md`; `memory-model` for atomic orderings).
3. Apply ONE complete targeted change and re-measure under identical conditions. Keep only when repo/correctness checks pass (ruling out skipped/cached/errored work) AND median gain exceeds `max(baseline spread, candidate spread, predeclared noise floor)`; revert neutral, inconclusive, or regressing attempts cleanly while retaining their ledger rows.
4. Confirm an existing or authorized local CI/budget regression guard holds the metric (reporting missing authority as a blocker rather than deploying remote monitors), and return the diff, identical-condition before/after measurements, and per-attempt ledger (`hypothesis`, `baseline`, `result`, `metric`, `tool`, `noise`, `correctness`, `verdict`).
