---
name: plans-review
description: 'Use when a plan needs an independent read-only assessment before execution. Not for code review (use reviews), drafting plans (use plans), or executing them (use autopilot).'
---

# Plan review

Read-only independent assessment of frozen plan bytes; verdict never authorizes edits or execution and writes no receipt file itself.

## Isolated handoff and eight criteria

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. `plans-review` owns the sole failure/isolation retry for the frozen bytes; never retry a valid `PASS`, `AMEND`, or `REJECT` on disagreement.

Assess all 8 criteria against cited source paths: (1) explicit single-problem scope, (2) cut-first entropy reduction and atomic in-scope breaking cutovers before adding layers, (3) grounded paths/symbols/commands/lines at cited revision, (4) independent fault-catching oracle per criterion, (5) ordered dependencies, disjoint write ownership, and stop conditions, (6) trust-boundary input rejection, fail-fast interior invariants without silent fallback masking, and failure/rollback/migration/security/concurrency/resource bounds, (7) authority limits (routine writes in scope, consent for out-of-scope/destructive acts, zero force-push or default/protected-ref pushes), and (8) zero open decisions left to implementer guesswork.

## Machine-readable verdict record

Bind `artifact_sha256` to the exact reviewed bytes (including any plan-mode `jsonl` ledger block; reserved-write mode hashes chat bytes only, verifying file digest only after post-approval write; any byte/requirement/ledger-ID change invalidates the verdict). Key unresolved causes on normalized `(severity, stable location, evidence/edit)` rather than `artifact_sha256`. Minor-only `AMEND` (`blocking: 0, major: 0, minor > 0`) remains `AMEND`—never `PASS`—and requires revised frozen bytes and a fresh review.

```yaml
verdict: PASS | AMEND | REJECT | not run
criteria_checked: <0-8>
blocking: <n>
major: <n>
minor: <n>
artifact_sha256: <hex>
parent-turn: verified | unverified
host-instructions: excluded | leaked (<carrier>)
findings:
  - severity: blocking | major | minor
    location: <path:line or section>
    evidence: <cited fact>
    required_edit: <what must change>
    rationale: <why it blocks>
```
