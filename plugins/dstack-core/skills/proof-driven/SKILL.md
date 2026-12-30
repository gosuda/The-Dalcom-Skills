---
name: proof-driven
description: 'Use when property-based testing or formal theorem proving (Lean or equivalent) requires zero unproven obligations inside explicit complexity and compute budgets. Not for remote, credential, or deploy mutations.'
---

# Proof driven

Prove bounded targets with zero unproven, skipped, or `sorry` obligations, >=80% line coverage, total covered definitions, and permanent deterministic regression tests for every discovered counterexample. Local VCS-recoverable writes only.

## Budgets (user overrides win; never self-raise)
Proof <=40 lines | Module <=400 lines | Lemma hypotheses <=6 | Declaration step/time <=prover default (60s) | Module check <=60s | Clean build/coverage <=10m | Property test <=default count (100) & 10s (record count + seed) | Repairs <=10/obligation. Split modules/lemmas when over budget; check only the active module in-loop under `timeout` and full build once at finish.

## Procedure
1. Verify target, runner, coverage command, writable scope, and explicit domain/termination assumptions (`exit 11` if framework missing).
2. Enumerate correctness, safety, invariant, and termination obligations (`exit 12` if missing), split definitions/lemmas/theorems or property concerns into modular files, and pair each obligation with an independent oracle (postcondition, conservation/metamorphic law, round-trip, reference state model—never restating implementation code).
3. Author all property/proof obligations up front across valid, boundary, empty, extremal, and invalid inputs; run and shrink failures to minimal counterexamples; turn each counterexample into a deterministic regression test before fixing the implementation offensively inside scope.
4. Exit `0` only when all proofs, properties, regressions, and >=80% coverage pass together (`exit 13` failed/unconverged proof with regressions reverted and counterexamples kept; `exit 14` coverage/obligation gap; `exit 15` budget exceeded).
