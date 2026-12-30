---
name: partition-scopes-to-subagents
description: 'Use when asked to partition non-overlapping scopes across subagents and drive each to completion. Not for concurrent independent sub-tasks: use fan-out.'
---

# Partition scopes to subagents

Execute user-partitioned non-overlapping scopes via dedicated per-scope implementer, cold-reviewer, and fix subagents, writing local briefs, artifacts, review/fix reports, and `actual-work-map.md` (local-only, VCS rollback).

## 1. Enforce disjoint write ownership and briefs

Verify every scope owns disjoint files (including orchestrator writes and one exclusive owner for shared manifests/integration surfaces) before dispatch; halt and ask if scopes overlap without explicit approval. Mark cross-scope discoveries `REPORT, DO NOT EDIT`. Adopt the user's DAG or a flat map and write one path-referenced contract brief per scope (never a line-by-line procedural patch script): end-state goal, owned paths, parent constraints and offensive invariants (parse once at trust boundaries, fail fast inside, zero compatibility shims or silent fallbacks), assigned in-scope caller migrations for atomic breaking cutovers, dependencies, non-goals, consumer-seam verification commands, report path, and completion predicate (forbidding placeholder stubs or unintegrated interface-only edits).

## 2. Implement, review in isolation, fix, and verify integration

1. Dispatch one fresh implementer per scope. On completion, audit each scope independently: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Mark `not run` scopes `blocked` (never `done`).
2. Dispatch a scoped fix subagent for blocking findings and re-review with a new read-only reviewer until clean; escalate cross-scope findings to the orchestrator map. On worker `BLOCKED` or crash, preserve disk work, verify the predecessor stopped writing, re-dispatch at most once from actual disk delta without unverified claims, and continue independent scopes.
3. Verify claimed test witnesses on live files and run full integrated verification on the assembled tree after all writes land. Return `actual-work-map.md` (per-scope `done|blocked|failed`, reviewer verdict or `not run`, two-axis isolation, fix count) plus per-scope brief, review, and fix files.
