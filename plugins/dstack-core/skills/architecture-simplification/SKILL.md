---
name: architecture-simplification
description: 'Use when the user asks to simplify an architecture, collapse modules or crates, or cut a dependency graph along a stated or architect-approved direction. Not for single-module cleanup: use simplify. Not for layout design from scratch: use architect. Not for single-module demolition: use breaking-driven.'
---

# Architecture simplification

Execute a subsystem layout cut so fewer modules, crates, and dependency edges remain while migrating every in-scope caller atomically and leaving zero shims, re-export stubs, or forwarding layers. Requires an explicit scope and layout direction (route open-ended design to `architect` first). Local VCS-recoverable writes only.

## Procedure

1. Bind scope, entering/leaving/internal edges (`file:line`), surviving contracts (derived from callers, tests, wire/storage formats, and configs), and layout direction. Stop if scope is vague or the baseline verifier/end-to-end check is red.
2. Apply the deletion test to every module and edge in scope: keep modules that hide a distinct volatile decision family behind a deep interface; mark pass-through tiers, single-adapter ports, duplicate owners, and dead edges as residue (unifying competing owners by consumer-need evidence). Keep seams private unless >=2 real implementations vary across them (`in-process` merge directly; `local-substitutable` keep seam internal; `remote-but-owned` / `true-external` inject port and assert outcomes, never mock echoes).
3. Cut over interior and in-scope exported module boundaries directly with all in-scope callers migrated in the same atomic commit slice. Require explicit per-surface human approval only before breaking out-of-scope external consumers, persisted wire/on-disk data at rest, or live external operator configs (keep on silence or `no`).
4. Collapse condemned modules/edges into surviving owners, migrate all static, config-selected, and build-variant callers, and sweep exact tokens until zero ghost references remain.
5. Run typecheck, native tests, boundary-import rules, and subsystem end-to-end checks after each slice; revert regressed slices while keeping prior green slices. Edit tests only for mechanical symbol/path migration or approved contract updates—never weaken assertions or write directory-shape pins.

Report scope, module/edge classifications, atomic slices and migrated callers, external boundary decisions, zero-ghost verification, verifier outputs, observed crate/module/edge deltas, and status (`simplified | already-at-floor | blocked`).
