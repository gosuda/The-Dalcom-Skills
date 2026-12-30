---
name: marketing-behavior-audit
description: 'Use when diagnosing observed buyer or market behavior with evidence before changing copy, offer, or interface. Not for running experiments or claiming uplift.'
---

# Marketing behavior audit

Diagnose observed buyer or user behavior from supplied test/analytics/peer-reviewed evidence and design reversible verification tests before copy, offer, or UI changes ship. Read-only in chat: scrape nothing, run zero live experiments, promise zero uplift, and refuse deceptive dark-pattern designs.

## Procedure

1. Require concrete `observation` (UI/copy/change details) and user-supplied `evidence` (optional `proposal`). Partition strictly into `observed facts`, `interpretations`, and `unknowns`; stop and name needed evidence if facts cannot support a hypothesis.
2. Form the minimal hypothesis set grounded in this case (stating case-specific confidence, rival hypothesis, scientific limits, and provisional flags where sources are thin).
3. Specify reversible test designs with all 7 required fields per test: `resolved uncertainty`, `minimal reversible change/observation`, `prediction`, `primary metric`, `countermetrics`, `backfire condition`, and `rejection rule`.
4. Audit autonomy/truthfulness risks (fake scarcity/popularity, hidden terms, coercive exits, vulnerable targeting), pairing every warning or rejected deceptive proposal with a concrete truthful alternative.
