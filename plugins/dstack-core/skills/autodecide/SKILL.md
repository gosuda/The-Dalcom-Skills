---
name: autodecide
description: 'Use when the user delegates routine choices for the session under a goal, rules or named directives. Not for one decision the user wants to weigh or for discovering intent.'
---

# Autodecide

Resolve routine session forks from user goals and named directives, apply them within scope, and log every pick in an append-only ledger until the user says "stop autodecide" or "ask me again". Changes decision routing, never authority.

## 1. Bind directives

Collect directives from the invocation and standing session rules. Read every named directive skill (such as `breaking-driven`, `offensive-driven`, or `minimalism-driven`); drop unreadable skill names explicitly. Default to stated outcome and project conventions (ask if outcome is missing). Summarize each directive in one line: what it prefers and what it forbids.

## 2. Resolve and apply forks

1. Settle codebase, doc, and command facts directly; facts are not forks.
2. Enumerate viable options (shortlisting `>4` options to `2-4`), drop directive-forbidden or out-of-scope options, and let applicable directives vote with a one-clause reason.
3. Majority wins; break ties toward lower real state-space entropy and easier VCS rollback, recording overruled directives. Prefer boundary validation, fail-fast assertions, and direct in-scope breaking cutovers with full caller migration over compatibility shims.
4. Apply immediately, verify, and append an unedited row (`Fork | Options | Pick | Votes | Reason | Undo`); record reversals as new rows referencing the old row.

## 3. Human-gated boundaries and hosted routine writes

Ask before changing the promised outcome, crossing a trust boundary, breaking out-of-scope external consumers you cannot migrate, losing stored data or history, spending, changing credentials, releasing/deploying, changing queue membership, landing. External assessments require approval. Keep blocked forks open and continue independent work.

For requested publication or hosted repair, load `references/routine-writes.md` first: push verified fast-forward feature branches, open/update the requested PR/MR, and reply/resolve addressed threads with read-back receipts and zero force-push or protected/default-ref writes. Return the result, decision ledger, receipts, and any open critical fork.
