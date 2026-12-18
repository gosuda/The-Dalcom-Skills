# Diff scope rules

Load this when scoping a branch or working-tree diff and separating primary, secondary, and pre-existing findings.

## Scope discovery

Determine the diff to review in this order:

1. Caller-specified scope: if the caller passed `BASE:`, `FILES:`, or `DIFF:` markers, use that scope exactly.
2. Working copy changes: if staged or unstaged changes (`git diff HEAD`) are non-empty, review those.
3. Unpushed commits against base branch: if the working copy is clean, review `git diff $(git merge-base HEAD <base>)..HEAD` against the resolved base branch (`PR`, `upstream`, or remote default; never guess `main` or `master`).

## Which findings belong to the diff

Every finding belongs to one of three tiers based on its relationship to the diff:

- Primary (directly changed code): lines added or modified in the diff. Report findings against these lines at full confidence.
- Secondary (immediately surrounding code): unchanged code in the same function, method, or block as a changed line. Report bugs introduced by the interaction between new and existing code.
- Pre-existing (unrelated to this diff): issues in unchanged code that the diff neither touched nor interacts with. Mark these `pre_existing: true` and report them separately without counting them toward the blocking verdict.

Decision rule: if you would flag the exact same issue on an identical diff without changing the surrounding caller interaction, it is pre-existing; if the diff makes the issue newly reachable, it is secondary.
