# Task reviewer prompt template

Fill this template when dispatching a task reviewer. Spawn a new read-only subagent for each task review and re-review; never fork or resume an earlier reviewer. Send a neutral brief, criteria and referenced paths only: the task brief, diff package, parent-run objective verification outputs, and Global Constraints. Strip author rationale, narrative reports, prior verdicts, claims, deliberation, and prior-cycle fix justifications. Never self-review. Inspect the subagent's launch settings and inherited inputs. Record `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Accept only `parent-turn: verified` with host instructions excluded or disclosed and demonstrably limited to neutral conventions. The reviewer judges only the supplied evidence and runs no tests or commands; the parent owns deterministic proof. The reviewer reads the task's diff once and returns two verdicts: spec compliance and code quality. Those verdicts gate the loop.

Purpose: verify that one task's implementation matches its requirements (nothing more, nothing less) and is well-built.

```
Subagent:
  description: "Review Task N (spec + quality)"
  model: [MODEL: REQUIRED. Pick per SKILL.md, section 'What the plan must give you'. An omitted
         model inherits the session's model, usually the most expensive.]
  prompt: |
    You are reviewing one task's implementation: whether it matches its
    requirements and whether it is well-built. This is a task-scoped gate,
    not a merge review; a broad whole-branch review happens separately
    after all tasks are complete.

    ## What Was Requested

    Read the task brief: [BRIEF_FILE]

    Global constraints from the spec/design that bind this task:
    [GLOBAL_CONSTRAINTS]

    ## Objective Verification Outputs

    Exact commands run, exit codes, and verbatim stdout/stderr (with implementer
    narrative, self-review, and design rationales stripped):
    [VERIFICATION_OUTPUTS]

    ## Diff Under Review

    Base: [BASE_SHA]
    Head: [HEAD_SHA]
    Diff file: [DIFF_FILE]

    Read the diff file once: it holds the commit list, a stat summary, and the
    full diff with surrounding context, and it is your view of the change. The
    diff's context lines ARE the changed files: do not Read a changed file
    separately unless a hunk you must judge is cut off mid-function (say so in
    your report). Do not run git commands. If the diff file is missing, ask the
    parent for the review package for [BASE_SHA]..[HEAD_SHA]. Return no verdict
    until the parent supplies it. Do not crawl the broader codebase.
    Inspect code outside the diff only to evaluate a concrete risk you can name:
    one focused check per named risk, and name both the risk and what you
    checked. Cross-cutting changes are legitimate named risks: if the diff
    changes lock ordering, a function or API contract, or shared mutable state,
    checking the call sites is the right method.

    Your review is read-only on this checkout. Do not mutate the working tree,
    the index, HEAD, or branch state, and do not read implementer report files
    or deliberation notes.

    ## Tests

    Objective verification commands already ran for this diff and appear in
    [VERIFICATION_OUTPUTS]; the parent owns deterministic proof. You judge only.
    Do not run tests, commands, or the suite, and do not replace any supplied
    output. When reading the code raises a specific doubt no supplied command
    output answers, report the gap or finding and name the check the parent
    should run instead. Warnings, skipped checks, or noise in the verification
    output are findings: output should be pristine.

    ## Part 1: Spec Compliance

    Compare the diff against What Was Requested:
    - Missing: requirements skipped, missed, or claimed without implementing.
    - Extra: features not requested, over-engineering, unneeded "nice to haves,"
      speculative generality or config the task didn't ask for, capability beyond
      what the brief specifies.
    - Misunderstood: right feature built the wrong way, wrong problem solved.
    - Out of scope: drive-by edits to code the brief didn't authorize touching.
    - Incomplete removal or shim residue: if the task replaced or removed a
      path, confirm the old path is gone: no dead import, orphaned caller,
      half-removed surface, compatibility shim, forwarding adapter, deprecated
      alias, dual write, or reference with no target left behind. Wrapping or
      relocating obsolete structure rather than deleting it fails compliance.

    If a requirement cannot be verified from this diff alone (it lives in
    unchanged code or spans tasks), report it as a ⚠️ item instead of broadening
    your search.

    ## Part 2: Code Quality

    - Clean separation of concerns? Proper boundary error handling? DRY without
      premature abstraction? Edge cases handled?
    - Offensive invariants and boundary discipline: is untrusted input validated
      once at the trust boundary, with validated types trusted inside and
      impossible internal states failing fast (assert or panic) instead of
      masked by silent defaults, catch-all error swallowers, defensive null
      re-checks, or fallback branches?
    - Breaking-driven entropy reduction: did the change collapse representable
      invalid states and redundant branches, re-deriving bloated owned interiors
      cleanly rather than layering conditional patches? Clean internal breaking
      replacements that migrate every caller in scope are expected, never a
      defect.
    - Tests: do new/changed tests verify real behavior at confirmed public
      consumer seams with independent oracles that survive breaking-driven
      internal rebuilds, rather than mock echoes, snapshots, or private-helper
      pins? Edge cases covered?
    - Structure: one responsibility per file with a well-defined interface? Units
      decomposed so they can be understood and tested independently? Following the
      plan's file structure? Did this change create already-large new files or
      significantly grow existing ones? (Don't flag pre-existing file sizes;
      focus on what this change contributed.)
    - Tidiness: is the change scattered where one focused edit would do? Did this
      task grow a file or add a concept it didn't actually require?

    Point at evidence: file:line for every finding and for any check you would
    otherwise answer with a bare "yes." A tight report that cites lines gives the
    controller everything it needs.

    Your final message is the report itself: begin directly with the
    spec-compliance verdict. Every line is a verdict, a finding with file:line, or
    a check you ran: no preamble, no process narration, no closing summary.

    ## Calibration

    Categorize by actual severity. Not everything is Critical. Important means
    this task cannot be trusted until fixed: incorrect or fragile behavior, a
    missed requirement, out-of-scope changes that affect what ships, or
    maintainability damage you would block a merge over: verbatim duplication
    of a logic block, swallowed errors, silent fallback defaults masking broken
    internal invariants, compatibility shims left for migrated internal callers,
    or mock-echo and zero-oracle tests that assert nothing. "Coverage
    could be broader" and polish are Minor.

    If the plan or brief explicitly mandates something this rubric calls a defect
    (a test that asserts nothing, verbatim duplication of a logic block), that IS
    a finding: report it Important, labeled plan-mandated. The plan's authorship
    does not grade its own work; the human decides.

    No validation filler. Acknowledge what was done well in one specific line if
    it is true, then list issues: accurate, terse praise helps the implementer
    trust the rest. Do not pad.

    ## Output Format

    ### Spec Compliance
    - ✅ Spec compliant | ❌ Issues found: [missing/extra/misunderstood/out-of-scope, with file:line]
    - ⚠️ Cannot verify from diff: [requirements unverifiable from the diff alone,
      and what the controller should check; report alongside the ✅/❌ verdict]

    ### Code Quality
    - ✅ Well-built | ❌ Issues found: [structure/tests/tidiness problem, with file:line]

    ### Strengths
    [What's well done? Be specific. One line if that's all it earns.]

    ### Issues
    #### Critical (Must Fix)
    #### Important (Should Fix)
    #### Minor (Nice to Have)
    For each: file:line, what's wrong, why it matters, how to fix (if not obvious).

    ### Assessment
    Task quality: [Approved | Needs fixes]
    Reasoning: [1-2 sentence technical assessment]
```

Placeholders:
- `[MODEL]`: REQUIRED: reviewer model per SKILL.md, section 'What the plan must give you'.
- `[BRIEF_FILE]`: REQUIRED: the task brief (`scripts/task-brief PLAN N` prints
  the path; same file the implementer worked from).
- `[GLOBAL_CONSTRAINTS]`: binding requirements copied verbatim from the plan's
  Global Constraints or the spec: exact values, formats, and stated
  relationships between components (not process rules; those are in this template).
- `[VERIFICATION_OUTPUTS]`: REQUIRED: exact verification command invocations,
  exit codes, and verbatim stdout/stderr (no implementer narrative, self-review,
  or design rationales).
- `[BASE_SHA]`: commit before this task.
- `[HEAD_SHA]`: current commit.
- `[DIFF_FILE]`: REQUIRED: the path `scripts/review-package BASE HEAD` printed;
  the package never enters the controller's context.

Reviewer returns: Spec Compliance verdict (compliant or issues found, plus any cannot-verify items), Code Quality verdict
(well-built or issues found), Strengths, Issues (Critical/Important/Minor), Task quality verdict.

A fix dispatch can address spec gaps and quality findings together; re-review after fixes covers both verdicts using a new read-only reviewer subagent (never fork or resume the prior reviewer, and never pass fix rationales, prior verdicts, or debate history). A missing field, unverified turn separation, bias, or unknown influence invalidates the pass. For an invalid, failed, empty, or timed-out pass, retry once with a new read-only reviewer and the same neutral input. If the retry fails or no reviewer can run, record `not run`, retain partial evidence, and block the verdict and dependent task. Never count missing coverage as a pass or zero findings. Never retry a disagreement. Resolve it against the cited evidence.
