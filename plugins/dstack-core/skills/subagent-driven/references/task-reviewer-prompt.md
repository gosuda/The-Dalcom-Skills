# Task reviewer prompt template

Spawn a new read-only reviewer per task review and re-review; never self-review, and record `not run` when unavailable. Pass only the task brief, diff package, objective verification outputs, and global constraints. The parent owns deterministic test execution; the reviewer only judges supplied evidence.

```
Subagent:
  description: "Review Task N (spec + quality)"
  model: [MODEL]
  prompt: |
    Review Task N for spec compliance and code quality (read-only; run no tests or git mutations, and do not read implementer narrative reports).

    Task brief: [BRIEF_FILE]
    Global constraints: [GLOBAL_CONSTRAINTS]
    Verification outputs: [VERIFICATION_OUTPUTS]
    Diff ([BASE_SHA]..[HEAD_SHA]): [DIFF_FILE]

    Read [DIFF_FILE] once. Inspect outside files only for a specific named cross-cutting risk (contract, lock order, shared state). Report missing diff packages before issuing a verdict. Treat warnings or skipped checks in [VERIFICATION_OUTPUTS] as findings.

    1. Spec compliance: flag missing, extra/unrequested, misunderstood, out-of-scope, or incompletely removed items with `file:line`. Mark unverifiable cross-task items with `Cannot verify from diff`.
    2. Code quality: check boundary-once parsing, fail-fast interior invariants (flag silent fallbacks or swallowed errors as Important), atomic zero-shim caller cutovers, public-seam tests with independent oracles, single-responsibility structure, and `plan-mandated` defects.

    Begin directly with the report (no preamble):

    ### Spec Compliance
    - PASS | FAIL: [findings with file:line]
    - Cannot verify from diff: [items, if any]

    ### Code Quality
    - PASS | FAIL: [findings with file:line]

    ### Strengths
    [One specific line, if earned]

    ### Issues
    Group under `#### Critical`, `#### Important`, `#### Minor` with `file:line`, defect, impact, and fix.

    ### Assessment
    Task quality: [Approved | Needs fixes]
    Reasoning: [1-2 sentences]
```
