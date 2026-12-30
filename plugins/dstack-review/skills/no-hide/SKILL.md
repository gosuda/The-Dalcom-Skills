---
name: no-hide
description: 'Use when the user asks to detect clever-concealment patterns that obscure real code structure. Not for refactoring the concealment away: use architect.'
---

# No hide

Scan every reachable source file inside a target scope (`file`, `directory`, `module`, or `diff`) read-only in chat for structure-concealing code across five forms (or one user-named form), grading each hit once (`High`: actively misleads/inverts meaning; `Medium`: extra decoding effort; `Low`: minor friction) without refactoring (`architect` owns refactoring).

## Boundary checks and five concealment forms

Return `{status: "target-missing", scope: <supplied>}` if unreadable/absent, `{status: "form-unknown", forms: [...]}` on unknown form filters, ignore non-source config/docs/generated files unless explicitly named, and mark unscanned budget remainders `incomplete`. Read full file bodies (not just exports) across all lines for:
1. `Abstraction layering and shim residue`: `>=2` forwarding/delegation hops on one call chain adding zero behavior, or a compatibility shim/forwarding alias whose callers all migrated in scope.
2. `Obscured naming`: implementation-mechanism names instead of domain concepts, or polarity-inverted names (`close()` opening resources).
3. `Implicit control flow and fake defense`: branching hidden in naming/comment/ordering conventions, silent fallback defaults or catch-alls past validated boundaries masking broken invariants, or loop termination driven by hidden global state/side effects.
4. `Indirection masking dependencies`: static/singleton/global mutable state access or eager compile-time wiring hiding the runtime dependency graph.
5. `Structure serving author taste`: file/module trees optimized for aesthetic nesting over reader mental-model navigation.

Return `{status, findings: [{file, line_or_range, form, severity}], summary, done}` (explicitly stating none-found when clean).
