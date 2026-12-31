---
name: frontend-fidelity-rebuild
description: 'Use when an authorized reference surface needs a clean-room frontend reconstruction across static, motion, and responsive fidelity. Not for styling or component work without a reference surface.'
---

# Frontend fidelity rebuild

Reconstruct an authorized reference UI from visual/motion captures alone (never reading reference source code) and prove parity across static pixel diff, motion timing/property deltas, and responsive breakpoint layout shift. Local reconstruction files + immutable `.outline/loops/frontend-fidelity-rebuild/<run_id>/receipt.json` only (VCS rollback; halt if scope drifts).

## Blocking authorization, frozen tolerances, blind rebuild, and cold gates

1. Require an upfront blocking user confirmation naming the reference surface and authorized scope (prose/prior/implicit consent never counts; write a `blocked` receipt and touch nothing if unapproved).
2. Freeze all four bounds before capturing or coding: `viewport set` (e.g., `375px`, `768px`, `1440px`), `timeline set` (load/hover/scroll animations), `per-gate tolerances` (static pixel-diff %, motion ms + property delta, responsive CLS/shift), and `round cap`.
3. Capture full-page screenshots + rendered DOM per viewport and video/frames per timeline (recording tool/browser/version; halt `blocked` if any capture fails), then build the clean-room reconstruction across all viewports and timelines.
4. Measure all three gates against frozen tolerances via isolated cold workers: For each independent review pass, dispatch a new read-only reviewer with only the artifact, rubric, and source paths (no author rationale or prior verdicts); never fork or resume, never self-review, and record `not run` if unavailable or failed after one retry. Any `not run` gate forces terminal class `blocked`. Iterate within `round cap` until all 3 gates pass (`success`), plateau (`stalled`), or hit cap (`capped`), persist `receipt.json` with per-gate metrics, tolerances, and two-axis isolation, and return the receipt.
