---
name: type-driven
description: 'Use when modeling domains, encoding state machines, making invalid states unrepresentable, or parsing at trust boundaries instead of scattering validation. Not for TypeScript config flags alone: use practice-typescript.'
---

# Type-driven

Make invalid states unrepresentable at compile time, parse untrusted input once at trust boundaries, trust types inside, and match state transitions exhaustively. Local VCS-recoverable edits with atomic in-scope caller migration.

1. Enumerate valid states, invalid states, and operations (`PRE`/`POST`, marking partial transitions).
2. Define compiler-enforced domain types before function bodies (ADTs/sum types, typestate, branded/newtype wrappers, derived schema types; skip vacuous wrappers that remove zero branches or invalid states). Migrate all in-scope callers directly to the typed signatures with zero stringly/boolean-flag shims.
3. Parse external inputs (JSON, RPC, CLI, env, DB, FFI) once at the edge into validated domain types; delete scattered post-boundary validation and defensive fallback checks inside.
4. Match state transitions exhaustively with zero catch-all wildcards (in languages without sum types such as Go, panic/error on `default` and report that exhaustiveness is test-enforced rather than compiler-proven).
5. Pass strict typecheck + full build with zero holes (`todo!()`, `any`, `TODO()`) and cover state x operation rejections where sum types are absent.

| File | Load when |
|---|---|
| `references/patterns.md` | Per-language ADT, checker, and hole patterns |
| `references/examples.md` | Worked boundary parsers and typestate machines |
| `references/formal-tools.md` | Dependent/formal type tools |
