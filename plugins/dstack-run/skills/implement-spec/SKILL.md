---
name: implement-spec
description: 'Use when a ticket DAG from a complete specification needs parallel execution into a verified integration branch, with an optional green draft pull request or merge request when the initial request explicitly asks for publication. Not for a settled ticket with no spec and not for ticket decomposition.'
disable-model-invocation: true
---

# Implement spec

Execute a complete specification and finite ticket DAG (or single `PRODUCT.md` + `TECH.md` feature ticket, updating checked-in specs in lockstep when design changes and halting if either spec is missing) into a verified local integration branch using parallel worktrees. Local-only by default; publish a green draft PR/MR only when explicitly requested with an exact destination (`references/routine-writes.md`, applying `After a merge` if a requested draft merges with unmet criteria). Require explicit target-bound human approval for worktree/branch cleanup deletions and any new credential use.

## 1. Validate DAG, brief workers, and integrate frontier

1. Without mutating anything, verify every ticket traces to the spec, defines measurable acceptance criteria, unique disjoint owned file scopes, named TDD seams, and acyclic valid dependencies on a clean repo (and valid GitHub/GitLab destination when publication is requested); halt `invalid-input` on any violation.
2. Create the integration branch from base. Save optional shared exploration notes outside the repo (`<repo-parent>/spec-notes-<slug>/`) and brief each worker by artifact/commit pointers with only its ticket, spec sections, owned paths, TDD seams, and verification command.
3. Run ready frontier tickets in isolated worktrees/branches: reset onto integration tip if drifted, write failing seam tests first, implement offensively (boundary parsing, fail-fast invariants, zero mocks of the SUT) inside owned files only, pass ticket checks, merge integration tip back, and integrate completed tickets in dependency order (halting affected paths `integration-conflict` or `blocked` on ambiguous conflicts or empty frontier while preserving worktrees).

## 2. Gate, cold-review, simplify offensively, and optionally publish

1. Run TDD seam proofs and all required checks on the integrated branch. Gate `review-clear` on an independent cold review per integrated revision: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt `review-blocked` if `not run`. Route actionable findings to bounded owning-ticket corrections and re-review until clean, halting `non-converged` on repeated/oscillating findings, unavailable checks, or scope widening.
2. Simplify offensively inside the bounded ticket file scopes: re-derive general contracts, execute atomic in-scope breaking cutovers migrating every in-scope caller in the same change with zero shims/aliases/flags (asking first only before breaking out-of-scope external consumer surfaces), delete dead branches/one-use wrappers, and re-run the native gate after each atomic commit (reverting on red).
3. Stop local-complete unless publication was requested. When requested, verify unprotected non-default head ref and publish draft PR (GitHub read-back of commit + required checks) or GitLab draft MR (`glab mr create --repo <target> --head <source> --source-branch <branch> --target-branch <target-branch> --title <title> --description-file <body-file> --draft -y`, reading back `opened`, `draft: true`, `sha`, merge/discussion/approval status, and head-matched `python3 "<path-to-skill>/scripts/inspect_mr_checks.py" --host <host> --project <GROUP/PROJECT> --mr <iid> --json`; preserve local branch as `publication-failed` or `publication-declined` on failure). Preview and delete only human-approved temporary worktrees/branches fully reachable from the verified integration branch (`cleanup-blocked` if uncertain).

Return ticket-to-commit ledger, integrated branch/SHA, check + review-clear isolation evidence, cleanup status, and draft PR/MR URL (or local-complete / exact failure terminal class).
