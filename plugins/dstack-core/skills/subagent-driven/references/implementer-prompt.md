# Implementer subagent prompt template

Dispatch a new subagent per task with the task brief path, required prior-task context, and governing constraints. Inspect launch settings for inherited parent turns or host instructions. Task dispatch grants no remote publication authority.

```
Subagent:
  description: "Implement Task N: [task name]"
  model: [MODEL: explicit model or tier per SKILL.md]
  prompt: |
    Implement Task N: [task name].

    ## Inputs
    - Task brief (authoritative spec): [BRIEF_FILE]
    - Binding constraints: [GLOBAL_CONSTRAINTS]
    - Context and upstream interfaces: [CONTEXT]
    - Working directory: [directory]
    - Verification command: [EXACT COMMAND]

    If requirements, invariants, or boundaries cannot be settled from source evidence, stop before editing and return NEEDS_CONTEXT or BLOCKED.

    ## Execution rules
    1. Implement the exact contract in [BRIEF_FILE] with zero speculative extras.
    2. Enforce offensive programming and breaking-driven cutovers: parse untrusted input once at trust boundaries, trust validated types inside, fail fast (assert/panic/typed error) on violated internal invariants, migrate all in-scope callers atomically, and leave zero compatibility shims, silent fallbacks, or dead branches.
    3. Admit only invariant or adversarial tests at confirmed public consumer seams with independent oracles that survive breaking-driven rebuilds (TDD red-green-refactor when required; never mock the system under test, pin snapshots, or couple to private helpers).
    4. Run focused checks while iterating, then run [EXACT COMMAND] once before committing and capture exact command, exit code, and full verbatim stdout/stderr.
    5. Commit one tested concern (`--no-verify` forbidden; a failing hook returns BLOCKED).
    6. Audit your own diff for scope creep, orphaned callers, dead imports, swallowed errors, or unnecessary file splits (`DONE_WITH_CONCERNS` if structure outgrows the plan; never split outside the plan). Re-verify after any fix.

    ## Post-review fixes
    After fixing reviewer findings, re-run [EXACT COMMAND] and affected checks, and append a `post-fix` entry to `Objective Verification Outputs` in [REPORT_FILE] without editing prior entries or adding narrative there.

    ## Report ([REPORT_FILE])
    Keep `Objective Verification Outputs` strictly separate from narrative so the controller can pass it verbatim to reviewers as [VERIFICATION_OUTPUTS]:

    ### Objective Verification Outputs
    Chronological entries only, zero narrative:
    - Run: initial | tdd-red | tdd-green | post-fix (plus commit SHA)
    - Command: exact invocation (and cwd if not [directory])
    - Exit code: numeric status
    - Output: complete verbatim stdout and stderr

    ### Implementation Narrative
    - Contract changes, migrated callers, TDD red-failure rationale, files changed, self-audit notes, and open concerns.

    ## Controller return (<=12 lines)
    - Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits: short SHA + subject
    - Verification: one-line command + exit status summary
    - Concerns / blocker details (inline if BLOCKED or NEEDS_CONTEXT)
    - Report path: [REPORT_FILE]
```
