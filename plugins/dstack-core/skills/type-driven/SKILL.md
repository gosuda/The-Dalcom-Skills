---
name: type-driven
description: 'Use when modeling a domain, encoding a state machine, hardening APIs, making invalid states unrepresentable, or parsing instead of validating. Not for TypeScript style or strictness settings: use practice-typescript.'
---

# Making invalid states unbuildable

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Domain mistakes should fail at compile time, not hide behind runtime defensive checks. This skill reduces real state entropy by collapsing illegal state combinations out of the type representation, parsing untrusted input once at the trust boundary, trusting types inside with fail-fast assertions where types cannot reach, and matching state transitions exhaustively.

It fits modeling a domain, encoding a state machine, hardening an API boundary, making invalid states unrepresentable, or parsing instead of validating. Reach for it when writing stateful logic, when a feature keeps growing a conditional chain or repeating a shape assumption across files, or when two booleans must stay in sync. For TypeScript style and strictness specifics, use practice-typescript instead. When the language lacks sum types (ADTs, sealed hierarchies, or an equivalent), as Go does, apply the distinct types and boundary parsers, encode states with the closest shape that references/patterns.md lists, and report that the compiler cannot check state exhaustiveness.

## Work from the domain inward

1. State the domain in one paragraph. List all valid states, all invalid states, and every operation with preconditions and postconditions. Mark partial operations as partial.
2. Design types first, before bodies. For each invalid state, choose a compiler-enforced shape (ADTs, phantom types, branded types, newtype wrappers, sealed hierarchies, opaque types, whichever the language supports). Give values that share a primitive type with different meanings their own distinct type validated once at creation so callers cannot swap them. When an authoritative schema owns a shape, derive or generate the type from that schema instead of maintaining a parallel hand-written definition. Match the domain structure to the behavior: use a state machine instead of synced booleans or phase flags, a typed model instead of loose parameters, a discriminated union, map, or registry instead of branching spread across files, a reducer instead of ad hoc mutations, and an index, queue, or normalized collection when the access pattern calls for it. Do not force new types when a shape is clear, local, and unlikely to grow, and reject any wrapper that adds indirection without removing branches or invalid states. Leave bodies unwritten until all types compile and every invalid state is unrepresentable.
3. Parse at every untrusted edge. External data (JSON, RPC payloads, CLI arguments, config files, environment variables, database rows), deserialization, FFI, and user input each get a `parse` constructor returning the new type. Never return `bool` and defer validity to callers. No scattered post-hoc validation remains outside the parse layer.
4. Encode state machine transitions as exhaustive `match`/`switch`/`visit` over the sum type. Treat incomplete-arm warnings as failures. Add the missing variant to the type; never add a wildcard arm to silence the checker, and never add runtime guards to cover a type-design failure. In a language without sum types, the compiler reports no missing arm, so end each state switch with a `default` arm that returns an error or panics.
5. Run the language strict type checker and exhaustiveness check, then the full target build. When the checker reports an illegal state is still representable, fix the type design rather than the implementation. Complete or remove every hole (`todo!()`, `any` casts, `TODO()`, `...` bodies, and equivalents in references/patterns.md) before proceeding.

Local reversible writes only: domain types, public signatures, and affected callers and tests, with rollback through version control or undo. No remote mutation. Finished work means every algebraic constructor is present, invalid states are unconstructible, matches are exhaustive, boundaries parse, and the target build passes. In a language without sum types, a passing build does not show that states are valid or matches are exhaustive. Instead, tests must cover every pair of state and operation from step 1 and assert the listed transition or an explicit rejection, and must show that constructors reject the invalid states. Report that the compiler cannot check state exhaustiveness.

## Reach for more only when

| File | Load when |
|---|---|
| `references/patterns.md` | Looking up per-language algebraic types, type checkers, or hole patterns |
| `references/examples.md` | Writing worked boundary parsers and state-machine constructors in a target language |
| `references/formal-tools.md` | Choosing dependent or formal type tools for high-assurance domain models |
