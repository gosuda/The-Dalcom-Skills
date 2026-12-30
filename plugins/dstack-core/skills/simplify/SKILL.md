---
name: simplify
description: 'Use when simplifying or autodecomplexifying a diff, branch, module, file set, or dependency slice while preserving required consumer behavior, collapsing real state-space entropy, dead code, unused settings, defensive interior clutter, and shallow wrappers, or routing deeper cuts to their owner. Not for cross-artifact residue sweeps: use guillotine. Not for breaking contract replacements: use refactor-break-compat.'
---

# Simplify

Collapse real structural entropy—reachable invalid states, independent branches, mutable state lifetimes, duplicate truth sources, shallow pass-through wrappers, and post-boundary defensive fallbacks—across a diff, module, or dependency slice while migrating in-scope callers atomically. Reject cosmetic line-golf or wrapper indirection that preserves old degrees of freedom. Local VCS-recoverable writes only; ask before breaking out-of-scope consumers or persisted data/wire formats.

## 1. Resolve scope and pin contract

- `simplify against <ref>` diffs against `<ref>`; a named path/module evaluates that full surface (`module` or `dependency` mode); otherwise resolve base from PR metadata -> upstream tracking -> remote default branch (stop if unresolved; empty diff exits `11`). `--surgical`, `added lines only`, or `no caller moves` restricts edits to diff-hunk removals.
- Derive required invariants and contracts from call sites, consumer-seam tests, and external boundaries, never internals. Run the baseline verifier first (stop on new baseline failures) and pin a real behavioral check at the public entry point before reshaping structure (pure dead-code deletion needs the verifier alone).

## 2. Route or classify essential vs residue

Route out-of-band levels cleanly (`breaking-driven` for entangled interiors needing contract re-derivation, `minimalism-driven` for new additions, `no-comments` for comment weight, `architecture-simplification` for multi-module layout collapses, `guillotine` for multi-artifact residue, `refactor-break-compat` for breaking contract modernization).

For cuts owned here, apply strict order: question unjustified requirements (ask if dropping crosses an external boundary), delete dead parts/flags/layers/retries first, collapse remaining parallel copies and shallow pass-through wrappers, shrink state lifetimes (`return > local > field > module > global`; derive values instead of syncing copies; parse once at trust boundaries and fail fast with offensive assertions inside), and verify deadness across static, receiver, config, and reflective/plugin paths before deleting.

## 3. Cut, migrate, cascade, and verify

Delete residue, fold special cases into the general law, inline single-use indirection, and migrate every in-scope caller, test, and doc reference atomically with zero shims, aliases, or tombstones. Run the verifier and public-seam pin after each atomic increment; revert immediately on red. Trace newly exposed single-path callers and orphaned fields/setup in both directions within scope until no further proven cut remains, then sweep code, tests, docs, and configs for zero ghost references.

For repo-wide `autodecomplexify`, rank complexity sources by descending count of distinct downstream consumers forced to change on a representative contract edit and route to the owning skill without inventing a deletion quota.

Emit the integrated summary and exact result block (`0` clean, `11` empty diff, `12` empty survivor set, `13` reverted regression, `14` new bloat reverted, `15` mixed-concern commit):

```text
simplify result
code:      <0 | 11 | 12 | 13 | 14 | 15>
base:      <resolved base>
cuts:      <owner skill and commit per cut, or uncommitted | none>
verifier:  <command and exit code>
inherited: <pre-existing untouched baseline failures | none>
```

| File | Load when |
|---|---|
| `references/quality.md` | Triaging structural shape signals in a diff or module |
| `references/efficiency.md` | Hot-path bloat, leaks, or recomputed work accompany structural cuts |
