---
name: from-first-principles
description: 'Use when rebuilding a design, organization, or API from irreducible primitives, integrating a new requirement from scratch, or pruning a bounded target down to a primitives map. Not for persona takes: use from-perspective.'
---

# From first principles

Read-only-target decomposition emitting one local artifact (`rebuild` spec by default, or `<target-name>-primitives.md` in `prune` mode). Zero remote or source mutations.

## Rebuild (default)

1. Classify the bounded target (`design | organization | api`), read all affected files, and list irreducible primitives (incorporating any new requirement as a foundational axiom; stop if a concept resists reduction rather than inventing primitives).
2. Dispatch a separate read-only worker given only the neutral brief, criteria, and source paths (target kind, constraints, and enumerated primitives); strip author rationale, current implementation shape, and prior debate, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on failure/empty/timeout, and record `not run` (writing no rebuild spec) if the retry fails or no worker is available. The worker derives the minimal structure forced solely by those primitives and tags unforced items as open assumptions.
3. Diff the derived structure against the current target and write the local rebuild spec: primitives, derived structure, per-element derivations, breaking cutover diff (types, callers, docs, examples, delivery slices), open assumptions, and isolation status.

## Prune

Inventory every component inside one bounded target, classify each as `primitive` (language/stdlib/single-purpose primitive or user-declared axiom) or `composite`, decompose composites recursively to primitive leaves (marking cycles `loop-detected` and incomplete runs `non-converged`), and write `<target-name>-primitives.md`.
