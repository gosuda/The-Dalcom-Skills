---
name: ideate-multiple-agents
description: 'Use when the user wants divergent ideas or an independently generated candidate pool grounded in the working repository. Requires at least two successful independent generation workers, a full-pool critic, and a separate reviewer. Not for refining one supplied idea: use brainstorm.'
---

# Grow ideas from independent workers

Generate a repo-grounded divergent candidate pool from `>=2` isolated generation subagents, filter via an isolated full-pool critic, and audit via a separate isolated reviewer. Coordinator writes only `docs/ideation/<slug>.md` (plus `.html` on leading `format:html`) and stops before planning, editing, or committing. Without real subagent isolation, stop with `blocked: independent-generation-unavailable`.

## 1. Frame, ground, and generate

Parse leading `format:html` (rejecting other flags) and slugify subject inside `docs/ideation/`; stop on empty slug or `blocked: target-exists` (never overwrite). Write a solution-neutral `"How might we..."` frame naming target actor, observable success, and constraints (`blocked: intent-underdefined` if actor/success is unestablishable). Ground in the repo with `file:line` anchors (up to 5 parallel read-only explorers across modules, which never count as generators; `blocked: subject-unidentified` if ungrounded).

Dispatch `>=2` concurrent read-only generators across distinct topic axes/frames (`6-8` candidates each: idea, rationale, inspected `file:line` or `external:<source>` basis, user value, hardest feasibility risk, differentiating decision), sharing zero peer candidates or coordinator preferences. Keep all returned items in the raw pool with `<worker>-<seq>` IDs; require `>=2` completed distinct workers covering all assigned axes (replacing failed axes blindly) or stop with `incomplete: independent-generation`.

## 2. Isolated critic, reviewer, direction cards, and output

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

- Critic sees grounding, assignments, worker outcomes, and full raw pool, returning `survive` or `reject` + reason per ID (naming retained ID on duplicates).
- Separate reviewer (the sole non-coordinator role seeing critic verdicts) audits independence, citations, consistency, and complete accounting (`raw == survive + reject`, returning `non-converged: incomplete-adjudication` on any ID/reason gap). For raw pools `>40`, slice into `<=25`-item sub-batches and merge via a separate read-only synthesizer/adjudicator.
- Give every survivor a complete direction card (problem, direction, value, hardest risk, differentiation, assumptions, single-job MVP scope, explicit non-goals with reasons, open questions), write `docs/ideation/<slug>.md` (plus parity-checked `.html` if requested) with full survivor/rejection sections and verdict accounting table, read back, and ask the user which survivor to pursue (or whether to reframe on zero survivors).
