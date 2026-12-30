---
name: smart-contract-secure-workflow
description: 'Use when smart-contract source needs a combined property, test, manual-review, fuzzing, and deployment-readiness pass before check-in or deployment. Not for audit prep. Not for guidelines: use smart-contract-guidelines-advisor.'
---

# Smart contract secure workflow

Execute a repeatable 5-stage pre-deployment safety workflow (`1. properties`, `2. tests`, `3. manual review`, `4. fuzzing`, `5. deployment prep`) over a non-empty contract directory (`blocked: no contract source` if missing/empty), writing only named local artifacts/tests/reports in the working directory (delete artifacts to roll back; zero deploys, publishes, credential edits, or remote mutations).

## Five ordered stages and isolated review gates

Run Stage 1 (defensive function/state/access invariants without exploit steps) and Stage 3 (reentrancy, unchecked calls, overflow/underflow, authz, front-running, oracle surfaces rated `critical..informational` or justified `not-applicable`) as separate cold passes: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Mark any `not run` stage `blocked`.

1. `Stage 1 (properties)`: extract named defensive assertions per public/external function, state variable, and modifier (listing skipped files if oversized).
2. `Stage 2 (tests)`: generate runnable property tests in the project's test framework (or standalone local assertion files; mark ungeneratable items `test-generation-failed` with reason).
3. `Stage 3 (manual review)`: run the isolated checklist audit with `file`/function citations and concrete fixes.
4. `Stage 4 (fuzzing)`: run Echidna / Foundry / Medusa against Stage 1 properties (recording tool, duration, corpus, violations; halt `non-converged` after 3 oscillating fix cycles), or mark `unavailable: no fuzzer in environment` with manual edge-case stress analysis and documented limits.
5. `Stage 5 (deployment prep)`: audit deploy scripts/configs for hardcoded addresses, missing constructor args, proxy init gaps, gas assumptions, and network params (stating real target vs generic mainnet fallback).

Assign honest per-stage statuses and overall verdict (`blocked` > `passed-with-unresolved` > `passed`), returning the consolidated Markdown report, properties, tests/logs, review notes, deploy checks, and Stage 1 + Stage 3 two-axis isolation.
