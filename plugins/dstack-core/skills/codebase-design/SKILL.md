---
name: codebase-design
description: 'Use when codebase-wide design or refactoring needs a cut-first decision before adding structure. Not for classifying supplied wrappers in chat (use tasty-abstraction), module interfaces or dependency ports (use architect), or directory layout moves (use organize-directories).'
---

# Codebase design

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Start by reducing real structural entropy: cut reachable states, branches, duplicate owners, defensive internal wrappers, and compatibility shims rather than splitting files cosmetically. Enforce offensive programming (parse once at trust boundaries, trust types inside, fail fast on broken invariants) and breaking-driven cutovers across in-scope interfaces. Keep four jobs distinct: this skill handles codebase-wide design and refactoring; `tasty-abstraction` classifies supplied wrappers in chat as `useful`, `bad`, `busy`, or `unclassified` without editing files; `architect` covers module interfaces, seams, dependency ports, and testability; `organize-directories` handles directory layout and moves that preserve history.

## Four checks

1. Before adding structure, show why no file, helper, flag, or branch can be removed or folded into the general case.
2. Compare callers with and without the abstraction. Allow at most one shallow layer that hides a decision likely to change. Reject stacked wrappers, forwarding barrels, and single-implementation ports.
3. Keep calls searchable through static call graphs, direct imports, and domain names. Forbid catch-all `utils`, `helpers`, `manager`, and `core` directories.
4. Stop when 1 to 3 plain files meet the contract.

Run in the parent. Do not start another worker for this skill.
