---
name: reduce-testing-time
description: 'Use when test wall time, per-test cost, or serial bottlenecks need reduction without weakening assertions or dropping invariants. Not for build time (use reduce-compile-time) or CI pipeline time (use reduce-ci-time).'
---

# Reduce testing time

Cut test wall time and serial bottlenecks without weakening assertions or dropping behavioral invariants (`select-only` runs read-only minimal check selection). Build time routes to `reduce-compile-time`; CI graph time routes to `reduce-ci-time`.

- Measured optimization (parent only): state invariants, profile per-test duration, peak RSS, CPU, and serial locks, then apply duration-balanced parallel bin-packing, pooled fixtures/containers, fake clocks/sleep elimination, fast/slow tiering, or changed-behavior scoping. Prove wall-time drop, flake/race stability, and identical planted-fault failure detection.
- `select-only` (parent only, explicit argument/phrase, strictly read-only—zero file/Git/remote/credential writes or test edits): map claims, changed paths, and touched languages to the smallest covering native typecheck/lint/test per claim (reusing prior results only when inputs, command, scope, and outcome are identical; re-running only failed/input-changed checks after edits). Return `blocked` (missing scope/command/proof or any mutation), `red` (check failure), or `deliver` (all claims proven, listing commands, scopes, results, and omitted-check reasons).
