---
name: fastopt
description: 'Use when a suspected hot path or named code region should get cheaper now, without a benchmark campaign. Applies the changes that remove work and add no complexity, proves behavior unchanged, and measures on a short or small-set workload. Not for a single measured fix that may add complexity: use optimize. Not for measured-floor campaigns: use optimize-extremely.'
---

# Fastopt

Make a named code path cheaper immediately by applying only complexity-neutral, behavior-preserving work removals inside the target region (local-only, VCS rollback, preserving pre-existing user edits). Any optimization trading complexity for speed (caches, indexes, new layers, new concurrency/shared state) stays an unapplied hypothesis routed to `optimize`.

## Admission test, one-at-a-time edits, and `<10s` measurement

1. Bound the exact user-named file/function/region + hot input shape (halt and ask if missing/ambiguous). Read cost drivers and run result-asserting checks first; set aside any path with red or missing result-asserting checks as proposal-only.
2. Load matching shared references when cost evidence applies: `references/zero-copy-and-allocation.md` (alloc/copy/layout), `references/simd-vectorization.md` (missed loop vectorization), or `references/concurrency-design.md` (existing locks/shards/queues; `memory-model` owns atomic orderings).
3. Admit an edit ONLY when all three hold on every input shape (including empty): (a) strictly less work by construction (fusing passes, hoisting loop invariants, dropping/pre-sizing intermediate collections, reusing in-scope values, early exit, lower-complexity stdlib op, existing batch API, deleting unread work), (b) zero added complexity/wrappers/flags/caches/shared state, and (c) identical results, ordering, errors, and side effects.
4. Apply one edit at a time: run `>=5` before/after timed runs (`<=10s` timeout each; use `small-set` label on scaled subsets, or `unmeasured` with zero speed claims when no `<10s` workload exists) against `threshold = max(baseline spread, candidate spread, predeclared noise floor)` (`noise floor undeclared` -> `0`). Re-run covering checks (reverting immediately on check failure, candidate timeout, or median regression `> threshold`), rule out errors/skips/unexecuted work, and record observed profile/counter limiters (`limiter unmeasured` if uncollected). Cold paths in scope take the same gate.

Return kept changes (removed work + medians/spreads/noise floor/limiter or `no measurable difference`/`unmeasured`), reverted changes, complexity-adding hypotheses with full benchmark designs, behavior-changing rejections, set-aside/unclassified paths, and final check output.
