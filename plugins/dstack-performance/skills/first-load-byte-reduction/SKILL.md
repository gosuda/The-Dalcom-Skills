---
name: first-load-byte-reduction
description: 'Use when a first screen needs lower transfer bytes without visual or behavioral change. Not for visual redesign or behavioral changes.'
disable-model-invocation: true
---

# First-load byte reduction

Shrink first-load compressed transfer bytes on named routes/screens to a frozen byte or percentage target while preserving 100% pixel and behavioral identity. Local asset/route edits only (VCS rollback; ask before adding or upgrading any dependency; visual redesigns and behavior changes stay out of scope).

## Frozen baseline, identity-preserving reduction, and receipt

1. Freeze target pages/routes, measurement browser/device/network context, and compressed-byte target upfront. Capture baseline total + per-resource compressed bytes (`HTML`, `CSS`, `JS`, `images`, `fonts`, `other`), full-page viewport screenshot, and rendered DOM.
2. Apply identity-preserving reductions (display-sized image compression, used-glyph font subsetting, JS tree-shaking, route code-splitting, critical-CSS inlining, non-critical deferral, Brotli/gzip).
3. Verify zero pixel diff on static views (identical final state on animated/lazy content) at the target viewport AND green test suite before classifying as `success` (target met + pixel identity + green tests), `stalled` (further cuts break identity/tests), `capped` (budget spent before target), or `blocked` (environment unrunnable). Persist `.outline/loops/first-load-byte-reduction/<run_id>/receipt.json` on durable runs and return the receipt summary + best reduction achieved.
