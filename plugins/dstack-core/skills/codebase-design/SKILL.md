---
name: codebase-design
description: 'Use when codebase-wide design or refactoring needs a cut-first decision before adding structure. Not for classifying supplied wrappers in chat (use tasty-abstraction), module interfaces or dependency ports (use architect), or directory layout moves (use organize-directories).'
---

# Codebase design

Start by removing needless structure.

## Four checks

1. Before adding structure, show why no file, helper, flag, or branch can be removed or folded into the general case.
2. Compare callers with and without the abstraction. Allow at most one shallow layer that hides a decision likely to change. Reject stacked wrappers, forwarding barrels, and single-implementation ports.
3. Keep calls searchable through static call graphs, direct imports, and domain names. Forbid catch-all `utils`, `helpers`, `manager`, and `core` directories.
4. Stop when 1 to 3 plain files meet the contract.

Run in the parent. Do not start another worker for this skill.
