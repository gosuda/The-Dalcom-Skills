---
name: fixed-view-visual-benchmark
description: 'Use when a visual needs repeatable fixed-view rendering and independent rubric scoring. Not for free-form visual review or subjective critique.'
disable-model-invocation: true
---

# Fixed-view visual benchmark

Render one frozen camera/scene/settings rig repeatedly under explicit human render consent and score each render independently against a frozen `0..10` weighted rubric (weights summing to `1.0` + minimum pass aggregate) until clearing threshold (`success`), plateauing (`stalled`), hitting render-interface failure (`blocked`), or exhausting the predeclared budget (`capped`). Local artifacts and `.outline/loops/fixed-view-visual-benchmark/<run_id>/receipt.json` only.

## Frozen rig, reproducible render, and cold rubric scoring

1. Freeze `Fixed view rig` (camera, scene, resolution, samples, lighting, post-processing, plus explicit seed/averaging strategy for stochastic renderers—never compare renders without one), `Rubric and threshold`, and `Render budget` before mutating anything, then obtain explicit human consent to render.
2. Render through the named reproducible interface (recording tool, version, parameters) and score each render independently against the rubric (never relative to the prior render): For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Block terminal classification if `not run`.
3. Stop on `success`, `stalled`, `blocked`, or `capped` (budget exhaustion is never `success` unless predeclared), write `receipt.json` (`render path`, per-dimension scores, weighted aggregate, threshold, isolation, terminal class), and return the receipt + best render/score.
