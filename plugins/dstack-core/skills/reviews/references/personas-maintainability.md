# Maintainability lens

Run on multi-file or structural diffs. Hunt real entropy increases and future-defect surfaces; cite `path:line` and name the concrete future break (`personas-_contract.md`).

Hunt:
1. Lying or deferring names (`helper`, `manager`, `utils`, `data`) and unnamed magic constants.
2. Representable invalid states, synchronized mutable copies, deep nesting (>3 levels), boolean selector flags, and special-case branches that belong in the general law.
3. Defensive internal clutter past validated boundaries (redundant null checks, impossible-state fallbacks, compatibility shims, pass-through wrappers, single-impl interfaces).
4. Duplicated logic (cite existing site via `ast-grep`/`git grep`) and leaky module seams forcing cross-module edits.
5. Explanatory or stale comments instead of clear types and names.

Cap at P2 with a named defect path; pure style is P3.
