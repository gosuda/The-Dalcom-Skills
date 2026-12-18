---
name: plan-review
description: 'Use when a plan needs an independent read-only assessment before execution. Not for code review (use reviews), drafting plans (use plans), or executing them (use autopilot).'
---

# Plan review

The verdict never authorizes edits or execution.

## Handoff

Start a new read-only reviewer for each pass. Never fork or resume an earlier reviewer. Never self-review or substitute a same-context review. Give the reviewer the artifact, rubric and sources only: the plan bytes, the eight criteria below and the cited source paths. Strip author rationale. Omit earlier verdicts unless the reviewer must audit one.

Report `parent-turn: verified` or `unverified` separately from `host-instructions: excluded` or `leaked (<carrier>)`. Require `parent-turn: verified` with either excluded host instructions or disclosed, demonstrably neutral conventions. A missing field, unverified separation, bias or unknown influence invalidates the pass.

If the pass is invalid, fails, times out, returns nothing or leaves coverage incomplete, retry once with a new read-only worker and the same neutral input. Never retry a disagreement. If the retry fails or no worker can run, record `not run`, keep partial evidence and block the verdict and dependent decisions.

## Check eight criteria

1. Scope: one problem with explicit scope.
2. Cut first: needless layers are removed before structure is added.
3. Grounded anchors: every cited path, symbol, command, and source line is verified against the cited revision.
4. Independent oracle per criterion: each acceptance criterion names an independent check and a plausible fault it catches.
5. Dependencies and writes: ordered dependencies, exclusive writes per scope, and stop conditions.
6. Failure and limits: failure, rollback, migration, security, concurrency, and resource limits are stated.
7. Authority: the plan complies with the hard limits: no implicit permissions; external or destructive actions require separate consent and recovery; never force-push, push to default or protected refs, or rewrite published history; stop at a hard limit without widening scope or approval.
8. No guesswork: no decision is left for the implementer to guess.

## Return a machine-readable record

Use `not run` if any criterion remains unchecked for lack of facts, sources or reviewer coverage. With all eight assessed, return `PASS` for no findings, `AMEND` for fixable gaps (an unresolved dependency, missing check or unverified anchor), or `REJECT` for a fundamental conflict with constraints. Stop before execution.

`artifact_sha256` is the SHA-256 hex digest of the exact plan bytes reviewed; any edit to those bytes invalidates the verdict and requires a new review.

```yaml
verdict: PASS | AMEND | REJECT | not run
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

On `AMEND` or `REJECT`, every finding carries `(severity, location, evidence, required_edit, rationale)`. On `PASS`, `findings` is empty and `blocking`, `major`, and `minor` are zero.
