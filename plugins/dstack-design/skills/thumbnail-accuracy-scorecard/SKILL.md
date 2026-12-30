---
name: thumbnail-accuracy-scorecard
description: 'Use when thumbnail concepts need real-size, accuracy-first scoring without misleading claims. Not for generating thumbnails or declaring winners that fail the accuracy rubric.'
disable-model-invocation: true
---

# Thumbnail accuracy scorecard

Render approved thumbnail candidates at exact published platform pixel dimensions (e.g., `1280x720` YouTube; halt if platform spec cannot be verified—never guess dimensions or generate thumbnails) and rank them through an independent accuracy-first `0..10` scorecard. Local renders and `.outline/loops/thumbnail-accuracy-scorecard/<run_id>/receipt.json` only.

## Frozen rubric, human asset gate, and cold scoring

1. Freeze platform + published dimensions, audience, candidate assets, round cap, and the fixed weighted rubric (`threshold >= 7.0`; `Claim accuracy < 5.0` disqualifies regardless of aggregate; ties break by `Claim accuracy` -> `Visual clarity` -> co-runners-up with no winner):
   `Claim accuracy (0.30)`, `Visual clarity at display size (0.25)`, `Composition/safe-zone fidelity (0.20)`, `Color and contrast (0.15)`, `Brand consistency (0.10)`.
2. Require explicit human asset approval before rendering (`approval_blocked` on denial/silence), then render every asset at exact platform pixels.
3. Score each render independently against the factual content summary and frozen rubric: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Any `not run` score blocks winner selection and terminal report.
4. Select winner + 2 runners-up (`success`), or terminate honestly as `no_accurate_winner`, `approval_blocked`, or `budget_exhausted`, writing `receipt.json` with bound, per-dimension scores, aggregate, disqualifications, ranks, and two-axis isolation.
