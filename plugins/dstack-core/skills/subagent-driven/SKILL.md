---
name: subagent-driven
description: 'Use when a user says execute with subagents or orchestrate, or hands over an ordered multi-task plan. Not for credential, paid, or deployment work, or any mutation outside the skill''s designated workspace.'
---

# Subagent-driven development

Execute an ordered multi-task plan through sequential per-task implementer and read-only reviewer subagents, followed by simplification and a whole-branch final review, tracking state in `.outline/sdd/progress.md` (reconstructed from `git log` after compaction). All worker writes stay local (no credential, paid, or deploy actions); if verified evidence contradicts an approved plan premise, load `references/assumption-failure.md`, emit its 8-field record, and pause only dependent clauses.

## 1. Preflight and per-task loop

Scan the plan for internal contradictions (batching any conflicts into one user question), read or reconstruct `.outline/sdd/progress.md`, and pick an explicit model/tier per dispatch. Work incomplete tasks one at a time in dependency order:

1. Extract task brief via `scripts/task-brief PLAN_FILE N` (or write manually if headings are not `Task N`) and record `BASE = HEAD`.
2. Dispatch a new implementer subagent using `references/implementer-prompt.md` with task brief, prior interface context, and explicit model/tier. Never edit the task while a worker is in flight. If a worker dies mid-task, save its diff, revert only its dirty/untracked files without `reset --hard` or `git clean`, and relaunch once with an updated brief naming completed work (`BLOCKED` on second failure); adjust model/split/context before retrying any stuck `NEEDS_CONTEXT` or `BLOCKED` return.
3. Build `scripts/review-package BASE HEAD` and run deterministic repo verification commands on `HEAD` in the parent, capturing exact exit codes and stdout/stderr.
4. Dispatch a new read-only reviewer using `references/task-reviewer-prompt.md` given only the task brief, diff package, parent command outputs, and verbatim Global Constraints. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and stop the chain as blocked. Never self-review.
5. Resolve `Cannot Verify from Diff` items centrally against full source. Dispatch one fix worker for Critical/Important findings (max 3 fix cycles per task, re-verifying and re-reviewing with a new read-only reviewer each cycle) before marking the task complete in `.outline/sdd/progress.md`.

## 2. Simplify, whole-branch review, and ship

1. After all tasks pass, run an in-scope offensive simplification pass (collapse special cases, dead branches, shims, and one-use wrappers in atomic verified commits; ask before removing live consumer surfaces).
2. Run `scripts/review-package $(git merge-base main HEAD) HEAD`, verify the branch in the parent, and dispatch a new read-only reviewer on the strongest model with only the branch diff package, task contracts, parent verification outputs, Global Constraints, and open Minor refs (max 3 fix/re-review cycles; record `not run` and block shipping if unavailable; never self-review).
3. Shape clean atomic commits. Without an explicit publication request, stop locally and report branch, commits, and review isolation. When publication or hosted repair was explicitly requested, load `references/routine-writes.md` and send only verified non-default, unprotected fast-forward pushes, requested PR/MR updates, and post-read-back replies/resolutions (never merge or force-push; external assessments require explicit approval).
