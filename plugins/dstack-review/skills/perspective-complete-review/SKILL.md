---
name: perspective-complete-review
description: 'Use when one named review viewpoint must run fix cycles until a fresh reviewer finds nothing. Not for multi-viewpoint review or remote, credential, publish, deploy, or irreversible changes.'
disable-model-invocation: true
---

# Perspective-complete review

Iterate isolated review-and-fix cycles on one local writable artifact from a single named viewpoint (such as `logic`, `races`, `panics`, or `vulnerability`) until a fresh cold reviewer returns zero findings from that seat. Local-only (touch only the target artifact, baseline copy/VCS anchor, and `<artifact-basename>.<viewpoint>-review.md`; restore baseline on user rejection; never edit out-of-scope files).

## Setup, isolated cycle loop, and recurrence fingerprinting

1. Require one existing writable local artifact and exactly one named viewpoint (else return `blocked` with zero writes), record baseline + initial acceptance-check output (`reviewer-verified only` vs `check-verified` when checks are omitted), and write the viewpoint charter separating machine-fixable defects (`logic`, `races`, `panics`, `vulnerabilities`) from human-owned questions (`taste`, `architecture`, `problem choice`).
2. Run each review cycle on a different model family when available (marking `same-family` otherwise): For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt `blocked` keeping check-verified patches if `not run`.
3. Drop out-of-charter findings (logging out-of-artifact items under human questions), apply minimal root-cause patches one-by-one for in-scope machine-owned defects, and re-run acceptance checks (reverting and logging unresolved any patch that fails checks or needs out-of-scope edits).
4. Fingerprint each defect by `(kind, function/component, trigger)` + reviewed tree OID/patch ID (tracking moved/renamed sites across verified patches without merging distinct sites). Repeat until a fresh cycle returns zero findings (`quiet`), or halt `non-converged` on exhausted caller cycle budget or repeated post-fix fingerprint. Return the review report and check-verified artifact (or restored baseline).
