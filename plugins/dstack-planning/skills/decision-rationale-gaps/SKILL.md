---
name: decision-rationale-gaps
description: 'Use when a current decision needs pressure-testing until the rationale is clear to a skeptic. Not for tasks requiring source or remote-system changes.'
---

# Press decision

Pressure-test an already-made decision one unstated gap at a time until the user explains every load-bearing assumption in their own words or surviving gaps are flagged for re-review. Read-only advisory dialogue in the main session (never run inside a subagent; never supply reasons for the user).

## Critic pool and single-gap loop

1. Isolate the bare decision statement (withholding surrounding option context from the critic) and seed a cold skeptic pool asking what an outsider would challenge, what is unstated, and what must hold: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt blocked if `not run` or nested in a subagent; end with `unresolved-critic-response` if output is unparseable.
2. Extract one sharpest unasked gap at a time (never batching checklists) and ask the user to explain it in their own words.
3. Close the gap only when genuinely explained; on restatement, deflection, or appeal to authority ("the agent suggested it"), pinpoint the vague clause and narrow further without repeating generic prompts.
4. When the pool drains or stops, return the neutral decision restatement, per-gap status (`closed` with user explanation vs `open` with named underlying assumption), gap counts, and re-review flags for open gaps.
