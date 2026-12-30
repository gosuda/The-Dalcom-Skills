---
name: prism
description: 'Use when one reviewer angle is insufficient because failure modes are heterogeneous, a claim needs cross-lens pressure before shipping, or a direction seems tunnel-visioned or inherited. Modes: artifact, direction. Not for source or remote-system changes.'
---

# Prism

Stress-test an artifact (`mode: artifact`, default) or work framing (`mode: direction`) across `2..5` (default `3`) independent failure-mode lenses in chat, reporting divergence first and treating convergence strictly as reassurance rather than proof. Read-only (zero file/VCS/remote writes; prune `.git`, `.references`, `node_modules`, `.outline`, `bin`, and `dist` during any tree scan).

## Neutral stripping, cold lens dispatch, and classification

1. Read the target end-to-end (halting `blocked` if missing/unreadable). Select `2..5` deduplicated lenses targeting genuinely distinct failure modes, each with a load-bearing rejection hypothesis (halting `blocked: independent lenses unavailable` with single-read output if `<2` distinct lenses exist).
2. Strip session-loaded framing (`artifact` mode: bare neutral review question, halting `blocked` if inseparable; `direction` mode: strip leading/conclusory language, noting unremovable bait).
3. Dispatch one isolated reviewer per lens: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Treat substantive premise refusals as `divergence lead` without re-priming.
4. Assign each lens `pass`, `fail`, `unclear` (thin evidence), `divergence lead`, or `not run`, classify obtained reads as `divergent-incompatible`, `divergent-compatible`, `convergent`, or `ambiguous` (1-sentence reason), and cluster shared-root reads without consensus/majority/vote wording.
5. Emit chat sections in exact order (`Stripped target`, `Lenses`, `Verdicts`, `Divergences` ordered incompatible->compatible in `artifact` mode or ambiguous->incompatible->compatible in `direction` mode, `Convergence` noting inherited-framing possibility in `direction` mode, `Decisive question` or `none (no lens conflict)`, and `Status` `complete|partial|blocked` with two-axis isolation).
