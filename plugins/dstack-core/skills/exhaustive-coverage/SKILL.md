---
name: exhaustive-coverage
description: 'Use when asked to prove coverage, find missing cases, or enumerate state, decision, requirement, or behavior space. Not for round-based or single-property tests: use askme, tests-practices.'
---

# Exhaustive coverage audit

Prove completeness across a bounded target space by algorithmic enumeration, independent second enumeration, per-cell verification, and dependency-ordered gap reporting. Read-only on target source; writes at most the requested manifest file. If target space is unbounded after one read, ask one bounding question and stop if still unbounded.

## Procedure

1. Name the space: `State space` (State x Event x Outcome matrix), `Decision space` (dependency-ordered axes), `Requirement space` (criterion-to-symbol/test map), or `Behavior surface` (in-scope exports and reachable paths).
2. Enumerate every cell (`id` + 1-line description) via structural/reference search and spec reads. Before checking cells, run an independent second enumeration from target + contract alone and take the union (surfacing boundary conflicts explicitly). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. If `not run`, emit no completed manifest.
3. Verify each cell via programmatic search, direct read, or independent invariant/adversarial test (never snapshot pins, mock echoes, or silence; use explicit reasoned argument only where no executable check applies). On code state spaces, structurally search for wildcard catch-alls masking unhandled constructors; classify every hit as a `gap` so offensive exhaustiveness holds.
4. Classify every cell as `covered`, `gap`, or `deferred` (requires named owner/follow-up) with a 1-line reason, emit `covered: N, gap: M, deferred: K, total: T` (or `exhaustive-manifest/v1` YAML when requested) plus dependency-ordered `gap` cells, and re-enumerate once after any user gap fix until zero new unclassified cells appear.
