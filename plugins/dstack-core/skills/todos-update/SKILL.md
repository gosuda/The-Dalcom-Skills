---
name: todos-update
description: 'Use when a message contains `TODO ADD: <requirement>` to record one requirement, when tasks are too vague or read as headings and need refinement into executable work, or when the user asks to update todos, resync the task list, say what to do next, or plan and tree have drifted apart. Not for retitling, reordering, or completing todos outside these branches.'
---

# Updating the task list three ways

Run exactly one local task-list branch per request (stopping to ask if multiple branches conflict); never execute implementation work or touch remotes.

## Three branches

1. `add` (literal `TODO ADD: <requirement>` only; missing/empty prefix returns `Refused`): bind one durable source (active plan/spec or `.outline/requirements/todo-add.md`). Return `Duplicate` if already in both native tracker and durable source, or ask and return `Conflict` on contradiction. Assign phase by owning domain, repair verified `requirement-source-write-failed` partial replays first, else append native todo with backlink -> write durable source with native ID -> read-back verify both (`Added`; if durable write fails, keep native item marked `requirement-source-write-failed` and return `Partial failure`).
2. `refine` (turn coarse/vague pending tasks into atomic verifiable tasks; requires current list in context): leave completed/in-progress items untouched (reporting vague ones), classify pending items (`atomic`, `compound`, `vague`, `unordered`, `unverifiable`), split `compound` items until each hides zero design forks, order by real output dependencies (marking independent work parallel), attach one observable acceptance check per task, and patch pending items in place (presenting in chat if phase reorder is required or no live tracker exists).
3. `resync` (reconcile task list against live tree + test/command proofs): recover any lost tracker items from session history, inspect files/tests/`path:line` anchors (claims without proof stay `still-open`), classify each item (`landed` + proof, `still-open`, `overtaken` + 1-line design-change reason, `blocked`, `newly-discovered`), patch in place (`restore -> append new -> mark landed -> remove overtaken`) with read-back verification, name single highest-unblocking next action (or single root blocker), and emit the delta report.
