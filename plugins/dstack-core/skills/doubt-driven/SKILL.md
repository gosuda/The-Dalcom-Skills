---
name: doubt-driven
description: 'Use when a non-trivial decision sits under uncertainty and correctness matters more than speed. Not for patch review: use reviews.'
---

# Doubt-driven development

Stress-test a non-trivial decision under uncertainty via a blind adversarial subagent critic before committing. Read-only in chat (returns recommendations, never edits); skip trivial edits with a one-line note, and use `reviews` for patch review.

## Procedure

1. State `CLAIM: "<statement>"` and `WHY THIS MATTERS: <consequence>` (stop if no compact claim exists) and isolate a single-read packet (`ARTIFACT`, `CONTRACT`, `SOURCES`; decompose `>500`-line changes first).
2. Dispatch an isolated adversarial critic (up to 3 cycles per unit, max 4 consults per task) using only `ARTIFACT`, `CONTRACT`, and `SOURCES` with an issues-only prompt targeting unstated assumptions, unhandled edge cases, hidden coupling/state, contract violations, defensive invariant-masking fallbacks, and failure modes. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.
3. Classify every finding honestly in first-match order: (1) `contract misread` (clarify `CONTRACT`), (2) `valid and actionable` (recommend concrete fix), (3) `valid trade-off` (document cost), (4) `noise` (missing context). Run the cheapest falsifying check on the top valid finding before looping. Escalate to the user if `>=2` cycles surface substantive findings with zero marked actionable, or if substantive issues remain after cycle 3. Return each `CLAIM`, two-axis isolation (or `not run`), classified findings, recommendations, and stop condition.
