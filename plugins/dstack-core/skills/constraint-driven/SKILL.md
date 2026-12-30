---
name: constraint-driven
description: 'Use when establishing measurable quality bars in CONSTRAINTS.md or implementing under non-negotiable budgets, limits, and invariant checks. Not for throwaway spikes or remote/deploy mutations.'
---

# Constraint-driven

Encode non-negotiable quality budgets as executable predicates in `CONSTRAINTS.md`, measure the baseline floor, and ship only changes where every constraint holds without bar-weakening. Local edits only.

1. Inspect stack, runner, and existing constraints once; convert vague prose into measurable predicates (ask <=4 defaulted questions only for unsettled dimensions/thresholds; in unattended runs enforce the floor directly).
2. Author/maintain root `CONSTRAINTS.md` with four sections: immutable floor (zero new lint/coverage/mutation/secret suppressions, stubs, deleted tests without commit rationale, or weakened thresholds), enforced table (`Dimension | Rule | Checked by | Runs at` using headless non-interactive commands preflighted via `command -v`), measured tightening table, and time-boxed exceptions (`ID | Rule | Path | Reason | Owner | Expires`, <=90d). Defaults when unstated: changed-line coverage >=80%, project coverage >=baseline, mutation >=60%, zero high+ advisories, LCP <=2500ms / CLS <=0.1 (only when a runnable URL exists), zero critical/serious axe issues, 0.5% tolerance.
3. Capture baseline measurements on the bounded file scope before editing, iterate with fast diff-scoped checks, and validate the finished diff against both baseline metrics and the floor guard (`references/floor-guard.md`) to reject threshold loosening, weakened tests, new suppressions, stubs/empty catches, or unapproved exceptions. Fix failures in code, never by weakening `CONSTRAINTS.md`; hold unmeasurable checks for human review and revert non-compliant slices.
