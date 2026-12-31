---
name: security-finding-verification
description: 'Use when a named security allegation needs a true-positive or false-positive verdict. Not for discovering bugs: use security-review. Not for adding controls.'
---

# Security finding verification

Verify one alleged security finding independently in chat (`true positive`, `false positive`, `inconclusive`, or `out of scope`), withholding reporter severity, impact claims, and prior triage notes until the independent trace and verdict are recorded. Read-only chat output (route broad vulnerability discovery to `security-review`).

## Cold verification, source-to-sink trace, and exploitability gates

For each independent review pass, dispatch a new read-only reviewer with only the artifact, rubric, and source paths (no author rationale or prior verdicts); never fork or resume, never self-review, and record `not run` if unavailable or failed after one retry.

1. Restate allegation type, component, and attacker position neutrally (halting `inconclusive` if claim is too thin or source is missing, or `out of scope` on class mismatch) and define the component threat model (attacker capabilities + entry-to-asset path).
2. Trace every code step from entry source to sink, marking any unverified hop `unresolved` (`inconclusive, unresolved data flow step` blocks any verdict).
3. Run OWASP Top 10 / CWE checks and known false-positive shape checks for the class (injection escaping/parameterization, path canonicalization, authz enforcement at call site, plaintext secret exposure, crypto primitive misuse, missing rate/CSRF/session design guards, permissive misconfig, missing integrity verification, unlogged attack steps, or custom class rule).
4. Evaluate exploitability across (a) attacker reachability, (b) threat-model harm, and (c) safe environment reproduction (building a safe PoC when all three hold, or structured proof when unsafe/unreproducible), survive an explicit adversarial self-challenge, and return `true positive` (with threat-model-derived severity/exploitability + remediation) or `false positive`, complete trace, gate results (or `not run`).
