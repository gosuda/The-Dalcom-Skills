---
name: guillotine
description: 'Use when dead, duplicate, superseded, or generated residue spans multiple artifact classes (code, docs, tests, configs, workflows) and must be cut cleanly while preserving required consumer behavior. Not for single-table or single-file cleanups.'
---

# Guillotine

Purge cross-artifact residue (code, docs, tests, deps, configs, workflows, checked-in generated copies) in atomic VCS-recoverable slices. Zero remote, history, credential, or untracked deletions.

## Procedure

1. Pin the observable consumer boundary and repository-native verifier command (stop if no provable boundary exists).
2. Build a fixed-revision ledger across touched artifact classes, labeling every examined candidate `Dead`, `Duplicate`, `Superseded`, `Generated residue`, or `Keep` (mark uninspected items `unread`; report `confirmed / (confirmed + overturned)` without extrapolating).
3. Prove every cut bidirectionally (candidate -> consumers and required consumers -> surviving owner, plus build/behavioral probe where static search is incomplete). Cut interior and in-scope surfaces with all callers migrated directly; ask for explicit approval before breaking out-of-scope consumers, user commands, or stored data.
4. Execute dependency-closed slices: migrate live consumers to the single surviving owner, delete obsolete code/tests/deps/configs/workflows together with zero shims or tombstones, fix generators if `just render` / codegen recreates residue, and cascade to newly orphaned artifacts inside scope until no proven cut remains.
5. Run boundary checks, native gates, and committed-tree searches (`git grep`) to prove zero residue; revert only any failed slice and reclassify it honestly.

Report ledger verdicts, deleted paths by artifact class, surviving owners, boundary/gate outputs, and any approval-gated external items.
