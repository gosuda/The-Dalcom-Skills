---
name: verification-before-completion
description: 'Use when a task, feature, or fix is called done, complete, finished, or fixed, or before a commit, PR, or next task. Not for fact-checking. Not for measuring.'
---

# Verification before completion

Read-only post-edit evidence gate required before calling any work done, complete, fixed, or passing, or before committing, opening a PR, or advancing tasks. Runs one proving action on the prepared target as given (zero file/git/fixture/cache edits, worktree creation, retries, or remote writes) and matches claim wording strictly to observed output.

## Procedure

1. Bind surface & single proving action: counts, paths, literals, runnable examples, and renders are checkable (`UNVERIFIED-NO-SURFACE` applies only when zero observable check exists). Pin workspace, full revision/snapshot, runtime/profile, test filter, and falsifiable metric threshold (for supplied benchmarks, evaluate spread and noise floor directly without re-benchmarking).
2. Execute after the last edit and read complete unmasked producer exit status + diagnostics (`PIPESTATUS` when piped, never trusting downstream filter exit codes or pre-edit runs):
   - CI claims: match exact tested SHA and run attempt; read failed step logs directly (missing events, skipped/canceled jobs, or wrong-SHA runs are `UNVERIFIED`, not passes).
   - Byte-exact stored-blob claims: stream `git --no-replace-objects --no-lazy-fetch cat-file blob <pinned-rev>:<path>` in memory to a full-draining comparator checking `PIPESTATUS` (`0` + `0` passes; producer/IO error -> `UNVERIFIED`; drained byte mismatch -> `FAILED`, never refreshing digests; `git archive` and repeat-generator claims require pre-existing independent inventories).
   - Host-load, absence, count, and layer claims: enforce task/wall-clock bounds under matched flags; prove producer exit `0` over the intended scope for absence; compute uncapped totals (treating capped output as lower bounds only); never conflate proof layers (mock != live provider, compile != runtime, dirty tree != per-commit proof, intermittent 1-run delta != proven causality).
3. Return exactly one terminal verdict—`VERIFIED`, `PARTIAL`, `UNVERIFIED`, `UNVERIFIED-NO-SURFACE`, `FAILED` (quoting exact failure output), or `TIMEOUT`—with the action run, observed output, supported/contradicted claim wording, and a 1-sentence reason on any non-`VERIFIED` state.
