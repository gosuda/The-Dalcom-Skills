---
name: subagent-driven
description: 'Use when a user says execute with subagents or orchestrate, or hands over an ordered multi-task plan. Not for credential, paid, or deployment work, or any mutation outside the skill''s designated workspace.'
---

# Subagent-driven development

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

An ordered multi-task plan becomes a chain of new subagents, each implementing one task, each gated by its own reviewer, with the whole branch reviewed once more before an atomic ship. You orchestrate. The ledger at `.outline/sdd/progress.md` tracks completion, and `git log` rebuilds it when sessions compact.

When verified evidence contradicts an approved premise, load `references/assumption-failure.md` and emit its eight-field record for the contradiction. Pause only clauses that depend on that premise and continue the independent runnable clauses. Do not change the approved promise to match faulty code.

Credential, paid, and deployment work stay out, as does any mutation outside the designated workspace. All worker writes (commits, briefs, reports, diff packages, the ledger) stay local, with version control as the rollback. Publishing is a separate parent-only step defined under "Close the branch and ship it whole"; a task dispatch, plan, or ledger grants no worker publication, reply, or resolve authority, and a local-only, read-only, advice, or summary invocation grants the parent none either.

## What the plan must give you

The plan file defines task boundaries, file scopes, and done criteria. Select a model or agent tier for each dispatch. Pass the model argument when the dispatch tool accepts one for that agent. When the tool rejects a per-call model, select the agent tier instead and record the choice in the ledger. An omitted model inherits the session model, which is usually the most expensive, so set one explicitly. Give each implementer only the task brief path, relevant context from earlier tasks, and every decision or interface it must respect. For each dispatch, inspect the launch settings and inherited inputs. Record any resumed session, inherited parent turns, or injected host instructions.

Before execution, scan the plan for self-conflicts (tasks contradicting each other, Global Constraints, or plan-mandated defects). Batch every finding into one user question. A clean scan proceeds silently.

Check the recovery ledger before starting: `cat "$(git rev-parse --show-toplevel)/.outline/sdd/progress.md"`. Tasks marked complete there are done. Resume at the first incomplete task. When the ledger is missing, reconstruct it from `git log` using the plan task order and the timestamps of commits matching each task concern. If no task commit exists yet, create the ledger with every task incomplete before the first dispatch.

## Run each task through implement, review, and gate

Work tasks in order, one at a time:

1. Split the task into one-concern work with explicit file boundaries. Two tasks editing the same file are not independent. Sequence or merge them.
2. Run `scripts/task-brief PLAN_FILE N`. It extracts the full task text to a uniquely named file and prints the path. That brief is the single source of requirements. The plan must head each task `Task N`: the script matches only that heading form and exits 3 for any other, so write the brief by hand for a plan with other headings.
3. Record the BASE commit (current HEAD) before dispatching.
4. Dispatch one new implementer with `references/implementer-prompt.md` filled in. Name the model or tier.
5. The implementer works, verifies, commits one concern, checks its own diff, writes a full report to the report file, and returns a short status: DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, or BLOCKED.
6. Resolve the status before moving on. Missing context gets supplied and the task re-dispatches. Reasoning problems re-dispatch on a more capable model. Oversized tasks split first. Plan errors escalate to the user. A worker saying it is stuck always triggers a change of some kind before retry. Never retry unchanged.
7. Run `scripts/review-package BASE HEAD`. It writes one file (commit list, stat summary, full diff with context) and prints the path. Use the recorded BASE, never HEAD~1. The parent owns deterministic proof: it also runs the deterministic verification commands on the exact candidate and records each command, exit code, and verbatim stdout/stderr; the reviewer judges that evidence and does not run or replace it.
8. Dispatch a new read-only reviewer with `references/task-reviewer-prompt.md` filled in. Send a neutral brief, criteria and referenced paths only: the task brief, the diff package, the parent-run command outputs and exit codes, and the verbatim Global Constraints. Strip author rationale, implementer reports, self-checks, prior verdicts, and prior-cycle debate.

   Only task and final reviews require isolation. For each pass, including re-review, use a new read-only reviewer. Never fork or resume an earlier reviewer. Never self-review. Reviewers judge the supplied evidence without running tests or commands. Record `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Accept only `parent-turn: verified` with host instructions excluded or disclosed and demonstrably limited to neutral conventions.

   A missing field, unverified turn separation, bias, or unknown influence invalidates the pass. For an invalid, failed, empty, or timed-out pass, retry once with a new read-only reviewer and the same neutral input. If the retry fails or no reviewer can run, record `not run`, retain partial evidence, block the dependent verdict, and stop the chain. Never count missing coverage as a pass or zero findings. Never retry a disagreement. Resolve it against the cited evidence.
9. Gate on audit clean and verifier green, then mark the task complete. For Critical or Important findings, dispatch one fix worker with the complete findings list. Re-review the change under step 8 without passing fix justifications or prior-cycle debate. Never squash or force through.

Requirements living in unchanged code or spanning tasks come back from reviewers as Cannot Verify from Diff items. Those never block: resolve each centrally before marking the task complete. A confirmed gap is a failed spec review. Return to the implementer, then re-review.

Never mark a task complete, run the final review, or report while a dispatched worker has not returned its status, and never do a worker's task yourself while it runs. An implementer that returns nothing because it died, hung, or was lost goes through the recovery section below and is relaunched once with a changed brief that names the work already done; a second failure marks the task BLOCKED and stops the chain.

A bare follow-up such as 'continue', 'orchestrate', or 'orchestrate more' resumes this run from the todo list or ledger and dispatches the next incomplete task, and a finished task is never a stopping condition. If a wait call aborts, check the worker's report file and its commits, never its agent handle, then resume from them. When a provider limit ends the run, write the resume state to the ledger and report the restart command.

## Close the branch and ship it whole

After every task lands, run `scripts/review-package MERGE_BASE HEAD` with MERGE_BASE from `git merge-base main HEAD`. Dispatch a new read-only final reviewer on the most capable model. Never fork or resume a reviewer. Never self-review. Record `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Require verified turn separation and at most demonstrably neutral inherited instructions. If the review fails, times out, returns nothing, lacks either field, or has biased or uncertain context, retry once with a new read-only reviewer and the same neutral input. If the retry fails or no reviewer is available, record `not run`, keep partial evidence and block the final verdict. Never retry a disagreement. Send a neutral brief, criteria and referenced paths only: the whole-branch diff-package path, task contract paths, parent-run objective verification command outputs (commands, exit codes, and verbatim stdout/stderr), verbatim Global Constraints, and unresolved Minor item references. Strip author rationale, author claims, reasoning, prior verdicts, and prior-cycle justifications. If the reviewer reports findings, send the complete list to one fix worker, then have a new read-only reviewer assess the changes.

Ship through the atomic path: sort work into atomic commits in detached HEAD. When the invocation itself requests publication or hosted repair to a stated stopping point, the parent proceeds without a second preview approval, opt-in token, or routine confirmation prompt: verify the remote and bind the current target, identity, and head OID, confirm without writing that the destination is a verified non-main, non-default, unprotected feature ref in the canonical repository or a verified permitted existing fork, and apply the checks and read-back `references/routine-writes.md` requires for the operation. Inside that scope the parent may create or fast-forward that ref, open or update the requested PR/MR, reply to relevant feedback, and resolve verified addressed resolvable threads only after the reply receipt and proof on the live head; a request to repair hosted feedback through resolution includes those routine push, reply, and resolve steps, not a merge. Before publication, replying, or resolving, load `references/routine-writes.md`; it states the general rules, and the concrete provider commands, guards, and receipts in this skill still govern. On drift discard the stale payload, rebind, and reverify in scope; read back an ambiguous result before retrying. Preserve explicit interactive checkpoints and narrower scopes. Unknown, protected, main, or default targets, force operations including `--force-with-lease`, and published-history rewrites block and are never overridden. If git-branchless `submit` cannot guarantee a fast-forward and these safeguards, stop before writing. Ask the user before consequential ambiguity or a scope change, live-contract removal, a disputed decision, credentials, sensitive disclosure, a new external send or upload beyond the requested routine steps, a host-mandated gate under its existing limits, or any item `references/routine-writes.md` places outside routine permission; external assessments still require approval, and needing approval for those items never blocks independent routine work in scope. Without an in-scope publication request, stop after the local atomic commits and report the branch name, commit list, and per-review isolation status.

Run this closing chain before the atomic ship above, in this order. Complete the implementation path first. Run this skill's own review and fix gate to green (audit clean and verifier green per task, then the whole-branch review), bounded at 3 fix cycles per unit. Past that bound, stop as blocked or non-converged instead of widening scope to unrelated code. Finish with an offensive simplify pass: re-derive the general case from contracts, delete old structure with no shims, aliases, or flags, collapse special cases, migrate every caller in the same change, keep one concern per atomic commit. Ask first before removing any live consumer surface, and stay inside this skill authority throughout. Run the verifier after each increment and revert the increment on red. End with a simplify compression pass over dead branches, duplicated logic, and one-use wrappers, with behavior preserved and checks green.

## Recover dead workers without destroying the tree

A worker dying mid-task leaves a dirty tree. Inspect first (`git status`, `git diff`) and save that worker's uncommitted diff and its untracked files under the workspace first, then revert only that worker's changes: discard its edits, remove the stray files it created, leave pre-existing uncommitted work untouched. Never blanket-reset or `git clean` the whole tree. A dead worker never resumes onto a dirty tree, and the next task never builds on uncommitted partial work.

Before retrying, inspect the designated workspace, commit objects, dirty and untracked state, report, and ledger. Verify which outcomes exist and which remain incomplete. Continue only the remaining work in that preserved workspace, with a brief naming completed work that must not repeat. Provider or quota failures with no productive execution are resource blockers, never evidence that a full redispatch will help. Partial work and ownership carry over. Resume and recovery continue the original invocation's scope and stopping point and grant no new push, merge, publication, reply, or resolve authority.

## Reach for more only when

| File | Load when |
|---|---|
| `references/implementer-prompt.md` | Dispatching a new task implementer subagent |
| `references/task-reviewer-prompt.md` | Dispatching a new task reviewer subagent |
