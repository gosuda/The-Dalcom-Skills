---
name: unblock
description: 'Use when a task, run, build, gate, or blocked backlog item is stalled on an obstacle, claimed blocker, dependency, or missing prerequisite and must be diagnosed and cleared to a real next action. Not for general root-cause code debugging (use grill-core), finishing an unblocked backlog (use do-it-now), or settling an unproved factual claim (use no-excuses).'
---

# Unblock

Verify whether a claimed blocker is live, clear every authorized local or stale obstacle, and reduce any real external/decision wall to one concrete unblocking action. Never weaken lints/gates, bypass approvals, or raise budgets without proof and consent. Route general code debugging to `grill-core`, full backlog execution to `do-it-now`, and unproved claim verification to `no-excuses`.

## Procedure

1. Bind the stalled task, gate, command, or issue/PR dependency (ask one question if none is identifiable) and inspect live tree, error output, locks, env/tool pins, and upstream states directly—never trusting stale labels or old logs.
2. Classify each obstacle and act from root outward (halting immediately with exact path on dependency cycles, and capping unproductive retries at 2 distinct hypotheses while advancing independent unblocked work):
   - `stale-status`: already satisfied live -> record proof, clear local status (ask separately before hosted tracker state/label edits; requested evidence replies on the named item use `references/routine-writes.md` with read-back, while external assessments require approval), and mark ready.
   - `local-fixable`: broken local path/env/cache/invocation or in-scope defect -> apply minimal reversible local fix and re-run the exact blocked step to prove exit `0`.
   - `dependency-chain`: in-scope upstream prerequisite unrun -> clear/order the root upstream unit first (paginating all hosted dependency states read-only when external).
   - `decision-gap` / `authority-or-external`: narrow to blocked unit + dependents, live evidence and exhausted attempts, the single human command/credential/approval/choice needed, and completed/runnable independent work.
3. Return `unblocked | partially-unblocked | blocked`, obstacle classifications with live proof, applied fixes + rerun output, or the single human action.
