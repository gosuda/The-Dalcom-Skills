# Implementer subagent prompt template

Dispatch a new subagent per task with the brief path, upstream context, and governing constraints. Task dispatch grants no remote or publication authority.

```
Subagent:
  description: "Implement Task N: [task name]"
  model: [MODEL]
  prompt: |
    Implement Task N: [task name].

    Brief (authoritative requirements): [BRIEF_FILE]
    Global constraints: [GLOBAL_CONSTRAINTS]
    Context: [upstream dependencies, interfaces, and resolved ambiguities]
    Working directory: [directory]
    Verification command: [EXACT COMMAND]

    If requirements are ambiguous, ask before editing. Otherwise:
    1. Implement only what the brief specifies; parse untrusted input once at trust boundaries, fail fast on broken interior invariants with zero silent fallbacks, and cut over in-scope callers atomically with zero compatibility shims.
    2. Add invariant/behavior tests at confirmed public consumer seams (TDD when required), using independent oracles that survive breaking-driven rebuilds rather than mock echoes, snapshots, or private-helper checks.
    3. Run focused checks while iterating, then the full verification command; capture exact command, numeric exit code, and verbatim stdout/stderr.
    4. Commit one concern with conventional prefix (never `--no-verify`; a failing hook is BLOCKED).
    5. Audit completeness, scope, tidiness, and test quality; fix issues and rerun verification.
    6. Write full output to [REPORT_FILE] and return a <=15-line status summary.

    Escalate with BLOCKED or NEEDS_CONTEXT when blocked by an open architectural fork, missing context, or unplanned restructuring. On post-review fixes, append a `post-fix` entry to `Objective Verification Outputs` in [REPORT_FILE] without editing prior entries.

    [REPORT_FILE] structure:
    ### Objective Verification Outputs
    Chronological entries only (zero narrative):
    - Run: initial | tdd-red | tdd-green | post-fix (plus commit SHA)
    - Command: exact invocation
    - Exit code: numeric status
    - Output: complete verbatim stdout/stderr

    ### Implementation Narrative
    Changes made, TDD note (if applicable), files touched, self-review notes, concerns.

    Return to controller:
    - Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits (short SHA + subject)
    - One-line test summary
    - Concerns / blocker details
    - Report path: [REPORT_FILE]
```
