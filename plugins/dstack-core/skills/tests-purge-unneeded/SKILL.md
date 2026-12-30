---
name: tests-purge-unneeded
description: 'Use when purging redundant, tautological, type-proven, or implementation-coupled tests and orphaned test setup with matched deletion proofs. Not for authoring tests (use tests-practices), hardening error paths (use tests-adversarial), or speed tuning without deletion (use reduce-testing-time).'
---

# Purge unneeded tests

Delete tests that add maintenance and coupling entropy without catching distinct consumer-visible faults, proving every cut within the declared VCS-tracked audit scope. Zero remote writes; preserve exact pre-probe bytes around any temporary Class D mutation.

## Proof classes & boundary guard

Never delete a test whose matched proof fails, whose static guarantee is diluted by `any`/unchecked dynamic paths, or whose production seam is reachable via dynamic dispatch/config/exports.

| Class | Required deletion proof |
|---|---|
| `A` Compiler guarantee | Cite the exact type/exhaustiveness check rejecting the invalid state (zero production edits). |
| `B` Tautology | Show the assertion follows purely from test setup/mocks regardless of SUT behavior. |
| `C` Subsumption | Run surviving tests green and map every deleted assertion to a surviving check. Required for protected boundary tests (protocol, error, security, real I/O, concurrency, `unsafe`, property invariants), confirmed by an isolated map review below. |
| `D` Survived mutant | Save exact pre-probe production file bytes, plant one plausible behavioral bug, observe the candidate test pass (compile/setup errors do not count; caught mutant keeps the test), immediately restore exact saved bytes, and re-verify green. |

For every Class C protected-boundary cut (unless running in read-only proposal mode), dispatch a new read-only reviewer given only the neutral brief, criteria, and source paths (candidate test, per-assertion map, surviving tests, and required cases); strip author rationale and mapping justifications, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on empty, timed-out, or failed output, and record `not run` (retaining the test) if the retry fails or no reviewer is available.

## Execution

1. Inventory all test files in scope (`blocked` if runner or production sources are unreadable), inspect production code/callers (`references/keep-vs-delete-table.md`, `references/{rust,typescript,python}.md`), and assign candidate proof classes (stopping after classification if read-only audit was requested). Keep same-type field-swap, parsing, and normalization checks unless Class C holds.
2. Execute matched proofs, delete proven-useless tests in atomic commits (updating in-scope references), run the full suite after each batch (reverting on regression), and cascade to newly orphaned fixtures, builders, and setup hooks until no proven cut remains.

Report deleted tests (`path`, `test`, `class`, evidence, commit SHA, plus Class C isolation status), kept tests with reasons, and final full-suite output.
