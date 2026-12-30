# Task reviewer prompt template

For each independent review pass (including re-review after fixes), dispatch a new read-only reviewer subagent given only the neutral brief, criteria, and source paths (`[BRIEF_FILE]`, `[DIFF_FILE]`, `[VERIFICATION_OUTPUTS]`, `[GLOBAL_CONSTRAINTS]`); strip author rationale, narrative reports, fix justifications, and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`, accepting only `parent-turn: verified` with excluded or neutral host instructions. Retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` (blocking the verdict) if the retry fails or no reviewer is available.

```
Subagent:
  description: "Review Task N (spec + quality)"
  model: [MODEL: explicit model per SKILL.md]
  prompt: |
    Read-only task gate: judge spec compliance and engineering quality from supplied evidence only. Do not mutate files or Git state, do not read implementer reports, and do not run tests or commands.

    ## Inputs
    - Task brief: [BRIEF_FILE]
    - Global constraints: [GLOBAL_CONSTRAINTS]
    - Verification outputs (parent-executed): [VERIFICATION_OUTPUTS]
    - Diff ([BASE_SHA]..[HEAD_SHA]): [DIFF_FILE]

    Read [DIFF_FILE] once (request it and withhold verdict if missing). Read files outside the diff only for a specific named cross-cutting risk (changed contract, lock order, shared state) and cite what you checked. Treat warnings, skipped checks, or noisy output in [VERIFICATION_OUTPUTS] as findings.

    ## Rubric
    1. Spec compliance: missing requirements, unrequested extras/config, wrong behavior, out-of-scope edits, or incomplete removal (orphaned callers, dead imports, compatibility shims, or aliases left behind after a cutover). Flag cross-task items unverifiable from this diff as `Cannot verify from diff`.
    2. Engineering quality: offensive boundary parsing once at trust edges with fail-fast interior invariants (flag defensive fallbacks for impossible states, silent default coercions, and swallowed errors as Important); atomic breaking cutovers across in-scope callers; real behavioral tests at public seams with independent oracles (flag SUT mocks, snapshot pins, and assertion-free tests as Important, including plan-mandated defects labeled `plan-mandated`); single-responsibility structure and zero duplication.

    Cite `file:line` for every finding. Start directly with the verdict; zero preamble or closing summary.

    ## Output format
    ### Spec Compliance
    - PASS | FAIL: [issues with file:line]
    - Cannot verify from diff: [items + what parent must check, or none]

    ### Code Quality
    - PASS | FAIL: [issues with file:line]

    ### Issues
    #### Critical
    #### Important
    #### Minor
    Each item: `file:line` -- fault, reachable consequence, concrete fix.

    ### Assessment
    Task quality: Approved | Needs fixes
    Reasoning: [1-2 sentences]
```
