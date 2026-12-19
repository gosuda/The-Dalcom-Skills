---
name: reduce-testing-time
description: 'Use when test wall time, per-test cost, or serial bottlenecks need reduction without weakening assertions or dropping invariants. Not for build time (use reduce-compile-time) or CI pipeline time (use reduce-ci-time).'
---

# Reduce testing time

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

State the invariants first. Run this measured optimization procedure in the parent only; it is separate from `select-only`. Measure per-test time, peak RSS, CPU use, and serial bottlenecks. Keep build, test, and CI timing separate in `reduce-compile-time`, `reduce-testing-time`, and `reduce-ci-time`.

Try bin-packing parallel jobs, pooling fixtures or containers, using fake clocks, removing sleeps, separating fast and slow cases, or selecting tests for the changed behavior. Never weaken assertions or drop invariants.

Compare wall time, repeat flake and race checks, and verify the same planted faults still fail.

## select-only

Only the parent runs `select-only`. Accept it as an argument or phrase, never as metadata. Do not change files or Git state, use credentials or paid services, publish, deploy, or act remotely. Do not repair failures, remove tests, or weaken assertions.

List the claims, changed paths, and touched languages. For each claim, choose the smallest project-native typecheck, lint, or test that covers it in each touched language. Add a check only for a distinct claim or fault. Use the full gate only when no narrower check covers a required claim.

Reuse prior evidence instead of rerunning a check only if the covered inputs are identical and the command, scope, and outcome are known. After a correction, repeat only the failed check and checks whose inputs changed.

Stop immediately with `blocked` for missing scope, an unknown language or required command, unavailable or inconclusive proof, or any required or observed mutation. Return `red` if a check rejects the candidate. Return `deliver` only when every required claim is proven. Report each command, its scope, and the observed result. Give a reason for each omitted check.
