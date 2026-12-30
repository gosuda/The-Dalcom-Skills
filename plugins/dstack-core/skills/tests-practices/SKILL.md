---
name: tests-practices
description: 'Use when developing fixes or features test-first in red-to-green slices with invariant or adversarial public-seam attacks and independent oracles. Not for post-hoc error-path hardening (use tests-adversarial) or deleting weak tests (use tests-purge-unneeded).'
---

# Offensive-first test practices

Treat red as an attack on a confirmed public seam, never a loose sketch or snapshot capture. Local VCS-recoverable edits only.

## Admission bar & budgets
Every test states: (1) quantified property/clause under attack, (2) confirmed public seam, (3) independent hand-derived oracle (never implementation recomputation, SUT mocks, snapshots, or incidental `Display` formatting), (4) concrete consumer-visible fault detected, and (5) negative-control red failure for the predicted mode. Every test must survive breaking-driven internal rebuilds with zero test-only production shims and zero assertions demanding polite fallback recovery from corrupted interior invariants that must fail fast. Never weaken assertions, mutate fixtures, or edit test and implementation in the same repair step.

Time budgets (user/stricter repo caps win; never self-raise; run all commands headless under `timeout`, reporting `budget-spent` after one cost-reduction attempt): fast test <=5s | slow test <=60s | inner loop <=30s | package slice gate <=5m | full suite <=15m (end only) | flake reruns <=2 | slice attempts <=8.

## Slice loop
1. List behavioral clauses + independent truth sources from spec/callers, ask once on contradictory requirements, and confirm the public seam.
2. Write the breaking attack suite (quantified properties + boundary/error/ordering probes; see `references/testing-styles.md`) and observe every attack fail red for its predicted reason (capture raw exit status/`PIPESTATUS` and selected test count—zero selected or compile errors are not red proof).
3. Implement minimal offensive production code (parse at boundary, fail fast on interior invariants, zero shims) until green with test files byte-identical to red.
4. Diff test/fixture bytes against red; revert any unapproved test drift immediately.
5. Fault-probe once: save exact pre-probe file bytes/hashes, inject one targeted logic fault, observe the attack catch it at the predicted assertion, restore exact saved bytes (aborting if concurrent edits touched the path), and rerun green.
6. Commit the vertical slice atomically and advance.

| File | Load when |
|---|---|
| `references/testing-styles.md` | Stateful, metamorphic, differential, real-dependency, or non-deterministic clauses |
| `references/test-best-practices.md` | Controlling clocks, RNG, I/O, concurrency, or flaky/slow tests |
