---
name: subagent-driven
description: 'Use when a user says execute with subagents or orchestrate, or hands over an ordered multi-task plan. Not for credential, paid, or deployment work, or any mutation outside the skill''s designated workspace.'
---

# Subagent-driven development

Execute an ordered multi-task plan via one isolated implementer and one isolated reviewer per task, followed by an offensive branch-wide simplification pass and final cold review before atomic local commits (or parent-only routine publication when requested). Track state in `.outline/sdd/progress.md` (reconstructing from `git log` after compaction); load `references/assumption-failure.md` to pause only dependent clauses when code disproves an approved premise.

## 1. Per-task implement, verify, and isolated review loop

Scan the plan upfront for self-conflicts (batching into one question if any), explicit-set model/agent tiers per dispatch, serialize tasks sharing any file, and resume at the first incomplete ledger task:
1. Extract `Task N` brief via `scripts/task-brief PLAN_FILE N` (or hand-write if headings differ), record `BASE = HEAD`, and dispatch a fresh implementer (`references/implementer-prompt.md`) to implement, test, commit one concern, write its report, and return `DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED` (never retry stuck/dead workers unchanged; on worker crash, snapshot its diff/untracked files and revert only that worker's dirty paths without `git clean`/blanket reset).
2. Run `scripts/review-package BASE HEAD` and execute deterministic project verifiers in the parent (capturing exact commands, exit codes, and stdout/stderr).
3. Dispatch a fresh reviewer (`references/task-reviewer-prompt.md`) with only the task brief, diff package, parent verifier outputs, and verbatim Global Constraints (reviewers judge supplied outputs without running commands; resolve `Cannot Verify from Diff` items centrally). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.
4. Repair Critical/Important findings via a single fix worker (up to 3 fix cycles per unit before halting `blocked`/`non-converged`), rerun parent verifiers, and re-review cold before marking the task complete.

## 2. Offensive simplify pass, final cold review, and atomic ship

Once all tasks pass, run a local offensive simplification pass (re-derive general contracts, assert invariants fail-fast, migrate all in-scope callers atomically, and delete old paths/shims/flags/one-use wrappers—asking first only before breaking out-of-scope external consumers—verifying each atomic commit green and reverting on red). Package `MERGE_BASE..HEAD` (`git merge-base main HEAD`), run parent verifiers on `HEAD`, and run one final cold review on the most capable model (<=3 verified fix-and-rereview cycles). Sort into atomic detached-HEAD/feature commits; if the invocation explicitly requested publication or hosted repair, load `references/routine-writes.md` and send verified fast-forward non-default unprotected feature pushes, PR/MR writes, and read-back-ordered replies/resolutions from the parent only (external assessments require approval; never merge or force-push).
