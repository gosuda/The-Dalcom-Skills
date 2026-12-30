---
name: dimensional-analysis
description: 'Use when code mixes units, fixed-point precisions, scaling factors, rates, prices, shares, or conversions. Not for type-level unit modeling: use type-driven.'
---

# Tracing mixed units through the code

Audit mixed-unit, fixed-point, scaling-factor, rate, price, share, and conversion arithmetic end to end by writing comment-only `D{decimals}{dimension}` annotations into in-scope files plus `DIMENSIONAL_SCOPE.json`, `DIMENSIONAL_UNITS.md`, and a root findings summary. Zero executable code, type, or logic changes (compile-time newtype/phantom unit modeling routes to `type-driven`). Always run all four phases to terminal non-`PENDING` states.

## Four-phase pipeline

1. Scope & vocabulary: scan `<project-root>` for mixed-unit/precision arithmetic, grade `CRITICAL | HIGH | MEDIUM | LOW`, and write `DIMENSIONAL_SCOPE.json` (`project_root`, `in_scope_files`, `discoverer_focus_files` narrowed to `CRITICAL`/`HIGH` only when `>50` files match, `recommended_discovery_order` = math libs -> oracles -> core logic -> peripheral, and `step2`/`step3`/`step4` initialized to `"PENDING"`; regenerate any stale/mismatched manifest). Derive `Base Units`, `Derived Units`, and `Precision Prefixes` into `DIMENSIONAL_UNITS.md` (empty headings + zero-finding exit if zero files are in scope).
2. Anchor annotation (`step2`): batch files (`<=10` single batch; `11-30` per category; `>30` `~8`-file category sub-batches) in `recommended_discovery_order`, annotating state vars, fields, params, returns, and literals with `D{decimals}{dimension}` comments. Persist `ANNOTATED | REVIEWED_NO_ANCHOR_CHANGES | BLOCKED` (`step2_reason`, `step2_retry_count`), retrying `BLOCKED` once; halt non-converged if any `PENDING` remains.
3. Algebraic propagation (`step3`): set `step3 = "PENDING"`, propagate dimensions across `*`, `/`, `+`/`-`, calls, and assignments, persist `PROPAGATED | REVIEWED_NO_PROPAGATION_CHANGES | BLOCKED` (1 retry), and tally `CERTAIN | INFERRED | UNCERTAIN` annotations, mismatches, and gaps.
4. Validation & reconciliation (`step4`): set `step4 = "PENDING"` and validate every file in waves of `10-30` (`CRITICAL`/`HIGH` step-3 mismatches -> remaining `CRITICAL`/`HIGH` -> `MEDIUM`/`LOW`) without rationalizing unbalanced dimensions (`VALIDATED | BLOCKED`, 1 retry). Keep confirmed step-3 IDs, separate refuted false positives, assign `DIM-XXX` to new mismatches, reconcile `coverage.unprocessed_files` (`path`, `blocked_step`, `reason`, `retry_count`) exactly against `DIMENSIONAL_SCOPE.json`, and emit the root summary (`project_root`, `vocabulary`, `annotations`, `findings`, `uncertainties_resolved`, `coverage`, modified files).
