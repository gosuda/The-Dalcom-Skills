---
name: no-naive-test
description: 'Use when writing, updating, or auditing tests so every test reduces real behavioral uncertainty through an independent oracle at a public seam, rejects mock echoes and snapshot pins, and survives breaking-driven internal rebuilds. Not for slice-by-slice TDD orchestration: use tests-practices. Not for repository-wide test deletion sweeps: use tests-purge-unneeded.'
---

# No naive tests

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Every test adds code, maintenance cost, and coupling potential. A test reduces real system entropy only when it eliminates genuine behavioral uncertainty by ruling out a plausible consumer-visible fault at a public contract seam. Naive tests do the opposite: they inflate line counts, lock accidental internal structure in place, block breaking-driven rebuilds, and pass while real invariants break.

This stance governs any task that writes, updates, or reviews tests. All mutations stay local and reversible within authorized source and test files, with version control as rollback and zero remote mutation.

## Put invariants in the representation before writing tests

Eliminate representable bad states before reaching for the test runner:

1. Push domain constraints into types, data layout, and parse-at-the-boundary constructors so invalid combinations cannot compile or cross the trust boundary. Skip ceremonial tests for shapes, nullability, constructor wiring, or field round-trips that the static type checker already proves.
2. Enforce interior invariants offensively. Past a validated boundary, assert or panic on impossible internal states rather than writing defensive fallback branches and tests that verify polite recovery from corrupted invariants.
3. Reserve behavioral tests for semantic laws types cannot prove alone: state transitions, conservation and ordering invariants, boundary conditions, concurrency interleavings, protocol compliance, and error semantics on invalid external input.

This check is complete when every test obligation targets a semantic contract law rather than a state the representation or an offensive invariant assertion should exclude.

## Reject high-entropy test patterns

Refuse to write, keep, or repair any test that adds coupling entropy without fault-detection power:

| Pattern | Why it raises entropy | Required replacement |
|---|---|---|
| Tautological echo | Recomputes the answer with the implementation's own formula or asserts values setup just assigned | Derive the expected outcome independently from the specification or domain law |
| Mock echo and internal spy | Replaces the system under test with mocks or asserts private call counts, call order, or helper boundaries | Exercise real in-memory or containerized components through the public seam |
| Snapshot and incidental format pin | Freezes serialized text, log wording, or field order nobody promised to callers | Assert the semantic fields, invariants, or documented wire contract |
| Happy-path padding | Repeats valid interior inputs that traverse the same branch while leaving boundaries and error paths unprobed | Replace duplicate interior points with one quantified property plus exact boundary and rejection cases |
| Mid-demolition test churn | Edits tests against half-migrated internal signatures while production structure is still moving | Stabilize the consumer contract and data layout first, then reconcile tests against the finished seam |

## Keep tests invariant under breaking-driven rebuilds

Bind every test strictly to the confirmed consumer contract (public signatures, documented wire or storage formats, and observable state transitions), never to internal helpers, intermediate representations, or accidental decomposition.

1. Before adding a test, apply the demolition test: if the module interior were deleted and re-derived from scratch to satisfy the same consumer contract, would this test still compile and pass unchanged? If not, move the test up to the public seam or drop it.
2. During a breaking-driven replacement or offensive pass, never add compatibility shims, dead adapters, or exposed private hooks merely to keep an implementation-coupled test alive. Delete or rewrite tests whose only failure is pinning demolished residue, while keeping every consumer-contract test intact.
3. Never weaken a real contract assertion, alter an independent oracle, or silence an error check to force a green run. Fix the implementation or stop and ask before changing an external contract.

This step is complete when every surviving or new test touches only the consumer seam and zero production shims exist solely for test access.

## Prove each test discriminates a named fault

Every admitted test must pay for its presence with concrete fault evidence:

1. Name the exact consumer-visible fault the test attacks (such as an off-by-one bound, dropped error, non-idempotent retry, stale read under reorder, or unvalidated boundary input) and its independent oracle.
2. Confirm fault discrimination. Observe the test fail for the predicted reason on the unfixed defect or on one isolated, byte-restored fault probe in the target logic, and pass on the sound implementation. Save exact pre-probe file bytes before any temporary fault injection and restore those exact bytes immediately afterward, verifying a clean diff and passing rerun. Compilation errors, empty test selections, and setup crashes do not count as behavioral detection.

This step is complete when each added or modified test has a named fault, an independent oracle, and verified red-to-green or fault-probe discrimination with clean byte restoration.

## What to hand back

Report the invariants moved into types or offensive assertions, the contract laws and concrete faults covered at public seams, any naive or implementation-coupled tests removed during an authorized rebuild, and the executed test commands with their observed discrimination results.
