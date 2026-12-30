---
name: tests-advanced
description: 'Use when a test needs metamorphic relations, a differential comparison, seeded simulation, TLA+ or Alloy modeling, a reusable formal check, open-loop load, real fault injection, exploratory testing, a quick critical-path check, one-off CLI reproduction or profiling, or repeated LLM evals. Not for full user journeys: use e2e. Not for browser or Electron UI: use browser-testing. Not for native desktop windows: use gui-testing. Not for repeatable terminal tests: use tui-testing.'
---

# Advanced testing

Select advanced verification procedures by the exact behavioral evidence and fault class required, loading only the matching reference per requested case:

| Evidence required | Procedure |
|---|---|
| Output relations across transformed inputs without a ground-truth oracle | [Metamorphic relations](references/metamorphic-testing.md) |
| Equivalence against a pinned reference implementation on a shared corpus | [Differential comparison](references/differential-testing.md) |
| Stateful/concurrent invariant preservation under seeded deterministic schedules and faults | [Deterministic simulation](references/simulation-testing.md) |
| Bounded TLA+, Quint, or Alloy protocol/state model checking or trace analysis | [Model checking](references/writing-tla-plus-specs.md) |
| Reusable project-local formal property verification or proof upkeep | [Formal verification](references/formal-verification-skill.md) |
| Service latency/error SLOs under open-loop arrival rates, ramps, spikes, or soaks | [Open-loop load](references/load-testing.md) |
| Steady-state survival or recovery on a disposable target under injected faults | [Fault injection](references/chaos-testing.md) |
| Time-boxed unscripted charter exploration producing reproduced defect reports | [Exploratory session](references/exploratory-testing.md) |
| Fast critical-path journey verification with explicit setup shortcuts and skip ledger | [Light journey](references/e2e-light.md) |
| Single interactive/non-interactive CLI reproduction transcript, output check, or profile | [One-off CLI reproduction](references/control-cli.md) |
| Graded multi-trial evaluation of nondeterministic model features, prompts, skills, or agents | [Agent evals](references/agent-evals.md) |

Route unit/property tests to `tests-practices`, parser fuzzing to `fuzzing`, modeling gates to `validation-first-driven`, change proofs to `proof-driven`, full multi-service journeys to `e2e`, browser/Electron to `browser-testing`, native windows to `gui-testing`, repeatable PTY suites to `tui-testing`, CLI ergonomics to `cli-for-agents`, corpus retuning to `model-retuning`, session forensics to `retro`, smoke targets to `run-smoke-tests`, defect repairs to `grill-core`, and perf tuning to `optimize`.

## Independent assessment and sandboxed execution

Dispatch cold review at four gates: (1) before model trials (audit tasks/graders/rubric against requirements without commentary), (2) before metamorphic input generation (derive relations from public contract alone without implementation/outputs), (3) after differential minimization (classify paired observations against spec without suggesting a winner), and (4) before editing a failed formal check or blaming source (compare property/bounds/counterexample against contract). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. External sends require separate approval.

Bind each procedure's scope, budget, cleanup, and stop rules without cross-procedure budget transfers, target only authorized local/disposable systems (running untrusted code strictly in credential-free, network-denied sandboxes), and return results, evidence, budget spent, and any `not run` coverage gaps.
