---
name: architect
description: 'Use when non-trivial code needs upfront data-and-interface design, codebase architecture needs shallow-module survey and deepening, or one module needs interface narrowing and honest seams. Not for visual mockups, deploy, or remote/irreversible changes.'
---

# Architect

Design deep modules, survey and collapse shallow pass-throughs, or narrow a module's interface while enforcing offensive boundary parsing, fail-fast interior invariants, and breaking-driven in-scope cutovers. Read-only unless edits are authorized within named files; return `no-design-needed` on trivial or settled tasks.

Vocabulary: `module` (interface + hidden implementation), `interface` (types, preconditions, invariants, errors, ordering, cost), `depth` (behavior hidden per interface unit), `seam` (substitution boundary with >=2 real implementations, never test-only production wrappers), `adapter` (implementation at a seam), `leverage` and `locality`.

## Modes

- New design: bound callers, trust boundaries, inputs, and failure modes. Sketch the caller usage surface and core data types/layouts first so illegal states are unrepresentable. Compare >=2 distinct structural sketches against leaky interfaces, hidden state, concurrency sharing, and seam honesty (`references/interface-design.md`); discard flawed sketches and derive modules, offensive boundary parsers, failure paths, migration, and public-seam proofs.
- Codebase survey (read-only): scan requested regions or change hotspots, read local glossaries/ADRs, inventory exported surfaces, run the deletion test on pass-through suspects, and rank candidates in chat by leverage/locality gain vs migration cost (`references/survey-ranking.md`; return `no-candidate` if none earns a cut).
- Deepen or narrow a module: classify dependencies (`in-process`, `local-substitutable`, `remote-but-owned`, `true-external` per `references/deepening.md`). Replace shallow layers directly rather than wrapping: absorb special cases, migrate all in-scope callers atomically, delete obsolete paths/shims, and pause for approval only on out-of-scope consumers or stored data/history. Enforce module entry-point visibility statically per `references/language-anchors.md` (tests cross the public surface like external callers; prove the import rule fails on a temporary deep import and passes once reverted).

Stop with an exact terminal label (`done | no-design-needed | no-candidate | blocked | blocked-by-decision | failed-edit | recovery-required | non-converged-interface | partial-result`), restoring pre-edit bytes on `failed-edit`.

| File | Load when |
|---|---|
| `references/survey-ranking.md` | Scoring and formatting shallow-module survey candidates |
| `references/deepening.md` | Classifying dependencies while deepening a module |
| `references/interface-design.md` | Comparing distinct interface designs |
| `references/language-anchors.md` | Enforcing language-native module visibility and import boundaries |
