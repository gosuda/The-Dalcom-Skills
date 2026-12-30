---
name: council
description: 'Use when the user asks for a council, second opinions, or parallel investigation. Not for cross-examination of existing proposals: use cross-critique.'
---

# Council

Investigate a question or decision in parallel across distinct read-only stances (default 3, such as optimist, skeptic, risk-auditor, or domain specialist) and synthesize one decision memo. Read-only advisory skill: mutate zero files, VCS, credentials, or remotes, and execute no decision unless separately authorized.

## Framing, parallel dispatch, and synthesis

1. Bind the question, user criteria, admissible evidence, and non-overlapping stances without widening scope (halting to re-bind if investigation drifts).
2. Spawn one isolated read-only worker per stance to gather evidence, position, and risks. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. If a stance ends `not run`, mark it inconclusive and keep the gap visible in the memo without dropping the stance; exclude and log any unauthorized mutation attempt.
3. Collect all completed stances before reconciling so early merging never buries dissent.
4. Return the decision memo (`converged` vs `non-converged`, never fabricating consensus): recommendation, consensus points, dissenting views, unresolved risks, supporting evidence per claim, and per-member two-axis isolation or `not run` status.
