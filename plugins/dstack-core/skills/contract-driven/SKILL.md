---
name: contract-driven
description: 'Use when crossing a trust or public API boundary, enforcing non-trivial preconditions/postconditions/invariants, or hardening untrusted input and stateful checkpoints. Not for remote or irreversible changes.'
---

# Contract-driven

Enforce explicit guarantees at trust and module boundaries so bad input is rejected at the edge and violated interior invariants fail fast (`assert` or `panic`) instead of corrupting state. Local VCS-recoverable edits only.

## Rules

1. Derive `PRE`, `POST`, and `INV` clauses from requirements (stop if requirements are missing; attach trace IDs only when downstream specs/callers require them; drop tautologies that restate implementation bodies; consult `references/examples.md` and `references/libraries.md`).
2. Enforce at the strongest layer: static types/`static_assert` first (add zero duplicate runtime checks for statically proven properties), active runtime boundary parsers on untrusted/external inputs (never compiled out; parse once into invariant-carrying types), shipped fail-fast assertions on cheap non-static internal invariants, and test or debug-only assertions for expensive $O(n)+$ invariants. Never disable a contract to force a green build.
3. HTTP error contracts (RFC 9110, RFC 9457, checked 2026-12-18): use one uniform error envelope (`code`, `message`, optional `details`) with exact statuses (`400` malformed, `401` unauthenticated, `403` unauthorized, `404` missing, `409` conflict, `422` semantic, `500` opaque server fault; `201` needs no `Location` when target URI identifies resource; `204` empty body; `status` in problem details matches HTTP status when present). When callers are in scope, cut over contract changes atomically without shims.
4. When moving an enforcement boundary, re-enumerate every entry path (callbacks, retries, replay, forks, Windows namespace/case/symlink identity, provider request schemas) and preserve error semantics across all newly covered entries.
5. For paid calls or engine checkpoints (e.g., RocksDB): freeze plan + pending request hash before billing (reconcile before retry); verify SHA-256 + byte length over all manifest/pointer/WAL/SST files (`CURRENT`, `MANIFEST-*`, `OPTIONS-*`, `IDENTITY`, `*.sst`, `*.log`, excluding `LOCK`/`LOG*`) on an immutable copy/CoW clone before open and after recovery.
6. Prove compilation/typechecks plus negative-control violation tests at real public seams (each failing when its guard is faulted in isolation).

| File | Load when |
|---|---|
| `references/examples.md` | Writing language-specific PRE/POST/INV assertions |
| `references/libraries.md` | Selecting contract libraries per language |
