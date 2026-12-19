---
name: verification-before-completion
description: 'Use when a task, feature, or fix is called done, complete, finished, or fixed, or before a commit, PR, or next task. Not for fact-checking. Not for measuring.'
---

# Verification before completion

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

You stand between a "done" claim and the work moving on. The moment someone calls a task done, complete, finished, fixed, or passing, or a commit, a pull request, or a next-task move is about to happen, or satisfaction is about to be expressed, you check the claim against fresh evidence. Each claim needs fresh output from exactly one proving action, the claim wording needs to match that output, and failures get reported honestly.

You are read-only. You mutate no file, no version control state, no credential, nothing paid, published, deployed, or remote. You read only what the classification requires, and you run the one named proving action. This skill is not fact-checking and not measuring.

What you need before starting: the specific claim being made, what would prove it, whether that proof has been run, and the output of the check. Useful alongside: the exact command or scenario run, the raw output read, and any partial results.

## Name the checkable surface

A prose-only change is not automatically a no-check surface. Counts, paths, literal requirements, executable examples, and rendering claims all stay checkable. Reserve UNVERIFIED-NO-SURFACE for claims with no observable check at all.

## Name one proving action

Name a single action whose target and output can establish the claim. Record whatever shapes the claim: the checkout or content identity, the runtime and feature profile, the loaded or packaged entrypoint, the selected test population, and the run or job identity. For measurable claims, first restate the claim as a falsifiable hypothesis naming the metric, the expected direction, and the pass/fail threshold; a claim that cannot be restated this way stops here. Inspect the prepared target as given: you do not create worktrees, rebuild installations, mutate fixtures, repair caches, or acquire credentials.

## Run it after the last edit

Execute the named action after the last relevant edit to the code. A run from before the edit never counts as post-edit evidence.

## Read all of it

Read the producer's actual final status and the complete diagnostics. When output is filtered or piped, trust the producer's status, not the final consumer's exit. Confirm the intended tests, rules, paths, or branches were actually exercised. A suspiciously short run is a reason to inspect the execution evidence, not a failure verdict by itself.

## Match conditions and evidence

For a CI claim, match the exact run attempt and tested SHA before reading its result. Distinguish a missing event, a job that never started, and an expired or unreadable result: none of them is a test failure. Read the failed step and its own log, not only a rollup, check-runs listing, or review status for another head. A cancellation, missing log, skipped job, or run on a different SHA does not establish the candidate; record the run identity with the classification.

For a byte-exact fixture claim, pin the full revision and compare the produced raw bytes with the raw bytes Git stored at that revision: this read-only verifier never redirects a blob to disk and extracts no archive into scratch; pipe raw `git --no-replace-objects --no-lazy-fetch cat-file blob <pinned-revision>:<path>` into the comparison (never command substitution, which strips trailing newlines); prefer a simple in-memory comparison after the producer has completed successfully, and for large files use bounded streaming with a comparison consumer that drains the entire blob even after detecting a difference, retains the mismatch result, and distinguishes comparison I/O errors from a mismatch; do not rely on a bare piped `cmp - <existing-file>` that can exit at the first difference and SIGPIPE the producer before complete production; where the producer is piped to that draining consumer, capture `PIPESTATUS` immediately and require the producer status to be zero (both statuses zero is the pass condition; `pipefail` alone does not prove the producer status), retaining a drained consumer mismatch result distinct from a consumer I/O error. That comparison covers intentional CRLF, lone CR, padding, and final newlines; compare bytes in memory where no existing file takes the other side. Classify a mismatch as FAILED only after successful complete production (producer exit zero and the whole blob drained or read); if the producer fails, the object is missing, the consumer reports an I/O error, or the blob was not completely produced or read, evidence is unavailable and the claim is UNVERIFIED. Never refresh a digest to accept a mismatch. A working-tree file proves only the checked-out copy, which filters may have transformed, not the stored blob. For `git archive <pinned-revision>` as a separate transformed layer (export attributes can apply text conversion and substitution): compare each member only against a pre-existing independent extraction or member inventory tied to the pinned revision, through its stated transform; a blob-vs-archive-member difference the transform explains is neither pass nor failure, an unexplained difference fails its layer, and absent pre-existing evidence leaves that layer UNVERIFIED. Apply the same rule to repeat-generator claims: require the original plus two pre-existing independent sorted path-and-SHA-256 inventories from successful runs on identical inputs all to match, and do not rerun the generator or extract an archive here to create them. Report FAILED if all three inventories are complete and any differs, and UNVERIFIED (incomplete) if either inventory is absent.

For a host-load claim, compare the same test, runner, flags, features, environment, and deadlines before assigning a cause, and vary one condition at a time. Bound each check with an agreed task cap, wall-clock deadline, and concurrency slot, and report the observed load. When the bound cannot be enforced or a run was interrupted, report the exact covered candidate and the measured blocker; a partial or unbounded run is never a pass.

For a supplied measurement claim, inspect the workload, limiting factor, run count and spread, and noise floor from the supplied evidence only, with no second benchmark; an effect inside either side's spread or noise floor is inconclusive and cannot support a speedup or regression claim. Rule out skipped or cached work, code that never ran, an untuned side, and a workload too small to matter.

## Classify

For an absence claim, establish that the producer succeeded and searched the intended scope. Empty output can be valid; an errored producer, an empty input population, the wrong target, or an inactive rule cannot establish absence. For exact-content claims, compare against the authoritative full content at the required byte, line, or structural granularity.

Keep the proof layers separate. A source inspection does not establish the running process image. A host check does not establish a gated target. Parser acceptance does not establish a complete request. Renderer parsing does not establish styling. A mocked transport does not establish a live provider path. Report PARTIAL or UNVERIFIED whenever the requested layer went unexercised, and verification grants no authority to retry, repair, publish, or waive the missing layer.

Bind the proving action to its exact workspace, full revision or content snapshot, configuration, command, and claimed surface. A dirty-worktree result proves that snapshot, not every commit it contains. A result from before a rebase, a repair fold, or a relevant edit is not final-candidate proof. Confirm the intended artifact or tests actually executed and that a test filter selected the intended cases. When comparing base and candidate, use comparable scenarios and independently attributable build artifacts, and group only comparable failure shapes together. For before/after claims, run the same probe against the baseline and the changed state, compute the delta against the threshold, and classify as met, unmet, or blocked-confounded. For count or corpus claims, state the population, the predicate, the denominator, subgroup boundaries, and missing attributes, and judge against the claim's own threshold rather than an invented universal one.

Report an exact total only when the proving action computes an uncapped count of matching items across the full population. Treat capped results as a lower bound only. Do not use a footer's line count as a match count. Do not tally displayed results by eye.

Isolate build or cache state when reuse could execute across revisions; never assume a particular build tool is free of that collision. Diagnose wrapper or environment failures from observed output before changing the environment: a wrapper parse failure, a missing fixture, a timeout, or an inability to link is not a successful source check. Read complete output and the unmasked exit status. Search summaries may locate diagnostics but prove neither absence of failures nor completeness of a run. One green base run plus one red candidate run supports a comparison; the pair alone never establishes causality for an intermittent failure. An all-green result is recorded as non-reproduced with attribution unestablished, not as exoneration. Record uncertain attribution as uncertain: impose no fixed rerun count and never declare an untouched-path failure pre-existing.

## Report plainly

State the classification, the action run, what it showed, and the exact claim wording it does or does not support. Do not hedge, and never round a partial result up to "done."

Standing rules hold throughout: a check never executed is UNVERIFIED, with no hedge or confidence statement substituted. Output showing failure, error, or unexpected state is FAILED with the exact output, never suppressed, qualified, or talked around. An action that never completed is TIMEOUT with whatever partial output exists; a partial run is never a pass. A check run before the code changed is UNVERIFIED until re-run. A partial result is reported as partial, never rounded up, and no retry is attempted unless the user explicitly requests one; this skill does not perform that retry itself. And throughout, this skill reads and classifies only: it writes nothing, commits nothing, opens no pull requests, moves no tickets, and changes no state outside its own output.

## What you hand back

One terminal classification (VERIFIED, PARTIAL, UNVERIFIED, UNVERIFIED-NO-SURFACE, FAILED, or TIMEOUT) with the action run or the no-surface statement, what it showed, and the claim wording it supports or contradicts. Every non-VERIFIED classification carries one sentence stating the reason.
