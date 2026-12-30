---
name: organize-directories
description: 'Use when a directory layout needs deciding, when a directory tree needs rebuilding because it is hard to read or its files are hard to find or have no obvious home, or when files must move without breaking imports, build files, or doc links. Not for module boundaries and interface seams: use architect.'
---

# Rebuild the directory tree from its consumers

Derive a clean, shallow directory tree from consumer evidence and cut over one target subtree per atomic commit with zero forwarding stubs, symlinks, or alias packages. Leave trees that already pass organization, readability, reachability, and elegance tests untouched. Local commits only; zero remote pushes.

## 1. Consumer contract and target layout

Exclude secret and user-restricted no-read/no-move paths upfront across all logs, searches, moves, and checks (stopping before any move whose proof an exclusion blocks). Derive the consumer contract from `git log --name-only` co-change sets, `grep -rn` import/build/config/doc references, newcomer feature vocabulary, and external path consumers.

Design the target tree from that contract alone:
- Group by domain/feature co-change (`catalog`, `billing`, `auth`), never kind bins (`utils`, `helpers`, `common`, `misc`); keep one concern per directory, fold single-child pass-through directories below toolchain-mandated prefixes, keep depth `<=4` below mandated prefixes and siblings `~12`, place tests/generated/docs in one consistent toolchain-idiomatic home, and lay out sibling features identically unless a named domain rule applies across matching siblings.
- Verify all four checks before moving: organization (next 3 likely changes each stay in 1 directory), readability (stranger locates features from top 2 levels), reachability (top 5 excluded-safe 6-month hot files resolve on first guess within depth/fan-out bounds), and elegance (minimal uniform rules).

## 2. Classification, boundary gate, and atomic subtree cutover

Classify every non-excluded directory as `Essential` (with target path) or `Residue` (deleted, never moved). Paths whose every reference resolves in-scope move directly without asking; external/published/config/CLI/unresolvable dynamic boundary paths require an explicit per-path yes/no from the user (`no` or silence keeps the path permanently).

Require a clean working tree on target paths and show the move/delete list before deleting. Per target subtree: record `git log --follow -- <old-path>`, `git mv` + migrate all in-scope references + delete residue in one change with zero shims, verify build + link checks + `git diff --cached -M --name-status` `R<score>` renames (splitting unrelated content edits or recording lowered `-M<n>` if needed), commit, verify `git log --follow -- <new-path>` preserves history (reverting to last green commit on failure), and confirm `grep` for old paths and residue returns empty.
