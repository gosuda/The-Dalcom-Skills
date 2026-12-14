---
name: todos-update
description: 'Use when user asks to update todos, resync the task list, say what to do next, or plan and tree have drifted apart. Not for coarse lists: use todos-enhance. Not for adding requirements: use todo-add.'
---

# Resyncing the task list with what actually landed

You reconcile the task list with the codebase and name the single next move. All writes stay reversible and local through the todo tool, with rollback through undo and no remote mutation, and no implementation happens here.

Use this when the user asks to update the todos, resync the task list, say what to do next, or the plan and the tree have drifted apart. It does not sophisticate coarse headings (that is todos-enhance) and does not add requirements (that is todo-add).

## Gather the three sources first

You need the current task list and the codebase state (file reads plus test or command output). Conversation context about design decisions is the optional third source for spotting overtaken items. Never mark an item complete without proof: test output, a command result, or a `path:line` reference. Someone saying an item is done is the claim under test, not proof. If the codebase state cannot be fully determined, return a partial result with explicit gaps rather than pretending the list is clean.

## Classify, prove, and write back

1. Read the current task list. If an earlier write lost or overwrote items, recover their exact text, phase, and state from session history. For steps 2 through 5, include missing items and substitute recovered entries for damaged ones. Report gaps rather than guessing.
2. Inspect the codebase: read changed files, run targeted tests or commands, and check `path:line` references to determine what actually landed for every item.
3. Read conversation context for design changes that may have overtaken items.
4. Classify each existing item exactly once:
   - landed: done, with proof.
   - still-open: unchanged, still required.
   - overtaken: a design change made it unnecessary.
   - blocked: cannot proceed until something external clears.
   - newly-discovered: not on the list, found during the work.
5. Keep every landed claim attached to its proof (the test, the command output, or the `path:line` that demonstrates it). An unproven completion stays still-open; record the proof gap in the report.
6. Use the todo tool's current identifiers or matching contract, not stale display text or assumed ordering. When the tool has patch operations, never reinitialize an existing list. Apply the patches in place, in this order:
   - Restore recovered items unless overtaken. Append missing items to their phase and amend overwritten items in place.
   - Append newly-discovered items to their phase.
   - Mark landed items done.
   - Remove overtaken items.

   When the tool can only replace the whole list, take a fresh full snapshot first. Capture the identity, text, completion, and in-progress state of each item. Do not write a replacement that cannot keep a required state. Otherwise write one replacement that carries the reconciled changes.

   Leave every other item untouched. Retagging does not reopen completed work. Read back the tracker. Verify that every landed item is done and no overtaken item remains. Check that each recovered or new item still required appears exactly once in its phase with the correct text and reconciled state. Verify that unaffected items retain their text and state.
7. Record a one-line reason for each overtaken item in the report. Never drop one silently. A dropped item with no recorded reason is indistinguishable from a forgotten item.
8. Name exactly one next action: the first still-open item whose blockers are all clear, stated as a concrete action rather than a heading. When two items tie, pick the one that unblocks more of the remaining list. When every remaining item is blocked, name the one blocker that has to clear first, one answer rather than a list.
9. Emit the delta only: what changed classification, and why.

If a todo tool call fails, stop writing and do not fabricate a list state. Read the tracker back and report the error, the writes that succeeded, and the list as it now stands. Say the list is unchanged only when no write succeeded.

The delta report lists Completed, Still open, Overtaken, Blocked, and New; every landed item cites its proof, and exactly one next action or one blocker is named. If any change remains unapplied or any stale item remains after read-back, report a partial delta instead of claiming reconciliation. List the remaining stale items and give a reason for each unapplied change.
