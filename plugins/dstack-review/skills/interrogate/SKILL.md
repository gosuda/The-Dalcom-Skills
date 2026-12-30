---
name: interrogate
description: 'Use when asked to "interrogate" or run an adversarial multi-model review of a supplied code artifact, where only findings proven by a run survive. Not for tasks that require source or remote-system changes.'
disable-model-invocation: true
---

# Interrogate

Fan one readable artifact, review scope, and concrete shared rubric out in parallel to `>=2` distinct isolated models, keep only command-reproduced intent-breaking findings, synthesize via a lead judgment model, and audit the synthesis with an independent read-only reviewer. Pure chat read-only (`blocked: artifact missing or unreadable`, `blocked: rubric missing or invalid`, or `blocked: insufficient model pool` on missing prerequisites).

## Isolated multi-model fan-out, command proof, and synthesis audit

1. Dispatch identical `(artifact, scope, rubric)` prompts concurrently to `>=2` isolated models without cross-sharing outputs, requiring exact command + observed output + broken intent per finding (logging failed models in the failure log without claiming full coverage).
2. Build a per-criterion agreement/dissent map across all models, rerun every finding's command locally, drop unrun or non-failing claims, and deduplicate shared root causes.
3. Have the lead judgment model (default first model) synthesize the full agreement map, per-criterion verdict, consensus vs dissent markers, and one action per criterion (`act`, `consider`, `note`, `dismiss`); if lead synthesis fails, return individual reviews + agreement map without blocking.
4. Audit the lead synthesis independently: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Disclose `not run` rather than claiming verified synthesis if the audit fails twice.

Return per-criterion verdicts/actions, agreement map, audited lead synthesis (with two-axis isolation or `not run`), failure log, and top next step.
