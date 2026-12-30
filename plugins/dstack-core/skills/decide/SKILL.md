---
name: decide
description: 'Use when the user has a fork and wants it resolved and applied, not explored: "decide this", "choose the path", or "decide and fix it". Not for discovering intent (use askme), ambiguity inside a stated request (use clarify), or delegating routine choices for the whole session (use autodecide).'
---

# Decide

Resolve one user-named fork from codebase evidence and apply the chosen option in the same turn. Local reversible edits only; route open discovery to `askme`, prompt ambiguity scans to `clarify`, and session-wide delegation to `autodecide`.

## Procedure

1. Search and read the codebase first; if code or conventions already settle the question, state the answer and do not ask.
2. If >5 options exist or criteria are unknown, enumerate/shortlist first. Otherwise present 2-4 single-select options ranked against standing user rules and real entropy reduction (preferring boundary parsing, fail-fast assertions, and direct in-scope breaking cutovers over shims), with `(Recommended)` first, post-change code consequence in each description, and diff/tree `preview` when visually distinct (never `multiSelect` overrides).
3. Apply the user's pick immediately (stating any overruled concern once without re-litigating; ask a fresh yes only before breaking out-of-scope external surfaces or non-git-recoverable state). Ask any newly exposed dependent fork immediately rather than banking a queue. If verification fails to converge, report `non-converged` with rollback state. Close in one line: fork, pick, and what changed.
