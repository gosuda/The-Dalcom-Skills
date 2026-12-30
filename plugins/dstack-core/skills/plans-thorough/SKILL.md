---
name: plans-thorough
description: 'Use when a new or existing implementation plan must leave no open decisions and pass an independent correctness and sanity check before handoff. Not for an ordinary outline (use plans), a read-only verdict (use plans-review), a four-perspective planning run with a task ledger (use autoplan), or checking completed work (use plans-complete).'
---

# Make a plan ready to implement

Write or revise one implementation plan in place until zero open decisions remain and an independent digest-bound review returns `PASS`. Read-only on product code; never executes commands, implements, commits, or publishes.

## 1. Ground and close every decision

Snapshot original requirements and pre-edit plan bytes first (blocking readiness if unrecoverable), inspect live consumers, code, tests, and build configs, and separate observed facts from proposed changes. State outcome, non-goals, affected consumers, permitted files, preserved invariants, and discriminating examples that reject plausible wrong implementations.

Trace every requirement across normal, boundary, failure, and retry paths; cut bloated paths and migrate in-scope callers atomically with zero compatibility shims; settle routine details from project conventions without menus. Order steps by dependency with entry condition, exact target, change, affected callers, exclusive writer, independent check, expected result, and migration/security/concurrency/resource bounds. Dry-walk the steps: stop and report the exact conflict or missing decision if any premise, source, or trade-off stays unsettled.

## 2. Freeze and run independent eight-check review

Allow 1 amendment cycle after initial review unless the caller sets another finite cap. Freeze exact bytes (`artifact_sha256`; chat-only when writes are reserved). Pass the frozen plan, original requirements + pre-edit plan snapshot, and cited sources to an isolated reviewer checking: (1) Scope traceability, (2) Cut-first simplicity/owner reuse and entropy collapse through direct zero-shim cutovers, (3) Grounding, (4) Fault-rejecting acceptance checks at confirmed public consumer seams surviving breaking-driven rebuilds, (5) Dependency/write-ownership sequence, (6) Failure/safety/resource bounds, (7) Authority limits, and (8) Zero implementer guesswork. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. External assessments require approval.

Require `PASS` (`criteria_checked: 8`, `blocking: 0`, `major: 0`, `minor: 0`, `findings: []`, zero open decisions, matching `artifact_sha256`); on `AMEND` (including minor-only), fix all supported findings, refreeze, and re-review once within cap; on `REJECT`, repeated cause, or `not run`, block handoff and report the exact gap.
