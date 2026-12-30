---
name: decide
description: 'Use when the user has a fork and wants it resolved and applied, not explored: "decide this", "choose the path", or "decide and fix it". Not for discovering intent (use askme), ambiguity inside a stated request (use clarify), or delegating routine choices for the whole session (use autodecide).'
---

# Decide

Resolve a fork the user named and apply the pick in the same turn. The user says "help me decide", "just decide this", "what should I do here", or "decide and fix it", and you end with the decision implemented and verified, not with a document.

## Ground the fork before framing it

Resolve from evidence first by searching and reading the codebase. Never ask what a search settles. A fork the code already answers is not a fork: read it, say what it answers, and do not ask.

## Frame one single-select per axis

If the fork has more than about five real options or no knowable criteria yet, hold the resolution: enumerate the field or surface the criteria first, then resolve the shortlist after. Otherwise give two to four options with the recommended one first, marked `(Recommended)`, each option naming what the code looks like afterward and carrying its consequence in the description. Where two options differ visibly, show the difference in `preview` as a diff or tree. Never use `multiSelect` for override semantics.

Rank the options against the user's applicable standing rules. If none apply or the rules leave a tie, say which task criteria guide your pick. Explain the tradeoffs behind your recommendation. A stated user preference becomes the recommended default only if the evidence supports it.

## Take the pick and act in the same turn

A pick that fits in one edit gets the edit. A pick needing a verify, keep, or revert loop is restated as its goal and executed as that loop. When applying one pick opens the next fork, ask it immediately with the settled decision restated in one line; never bank a queue of questions to fire at the end. When the user picks what you would not, execute the pick, state the concern once, and never re-litigate. When the pick removes an observable surface or cannot be reverted from git, state one concern and require a yes before applying; without confirmation, leave the working tree unchanged. A verify/keep/revert loop that does not converge is a stop: name the non-converged state, leave the partial result with its rollback path stated, and never pretend the decision landed.

## Output
Name the fork, the pick, and what changed.
