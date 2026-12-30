---
name: mutual-sync
description: 'Use when the user and agent may hold different pictures of current state after a gap, sync request, or exposed stale claim. Not for durable memory persistence.'
---

# Mutual sync

Reconcile divergent user and agent assumptions into one confirmed in-chat truth ledger before substantive work begins. Strictly read-only: mutate zero files, VCS refs, credentials, or remote state; stop with `blocked: requested action exceeds read-only authority` if asked to mutate.

## 1. Bound entry mode and topic

Classify silently (`pre-work` from task prerequisites, `mid-session repair` from disputed claims, or `cold re-entry` from live worktree, open tasks, branches, and new domain terms). Keep to the named or inferable topic; on a bare uninferable invocation, ask one single-select question (`2-3` candidate scopes) and return `blocked: scope not selected` if unanswered.

## 2. Ground claims and arbitrate

Verify in-repo claims via targeted reads/searches, `git status`, and the latest 15 commit summaries (never full-repo dumps). Attach `file:line` to verified claims and `[unverified]` (with owner and missing source) to unverified ones. Correct stale user beliefs and wrong agent assumptions symmetrically using `file:line` evidence; label user intent or inaccessible external state `[user-attested]`; preserve unresolved dissent with its owner instead of forcing false consensus. Ask at most 3 questions, strictly for facts only the user owns.

## 3. Emit ledger and confirm

Render every claim in exactly one bucket:

| Bucket | Content |
|---|---|
| Agreed facts | Claims accepted by both sides (`file:line` or `[user-attested]`) |
| Corrected beliefs | Prior holder and `file:line` evidence establishing the correction |
| Open assumptions | `[unverified]` or disputed claims with owner and preserved dissent |

Ask one blocking choice: `Shared context confirmed (Recommended)` or `Corrections needed`. Re-ground only edited claims on correction; if an identical dispute repeats without new evidence, return `non-converged: shared context not confirmed` with the latest ledger. Once confirmed, return `confirmed: shared context established` and offer once to persist (without writing any file here).
