---
name: to-greenfield
description: 'Use when the user says "greenfield this" or "rescue this codebase", names a field color (red, dark, blue, brown), or asks to diagnose and land the first corrective replacement in one troubled subsystem. Not for specs or remote/irreversible changes.'
---

# Rescuing a subsystem toward greenfield

Diagnose one bounded subsystem from read-only source + native verifier evidence, classify its highest-priority field (`Red > Dark > Blue > Brown`, or already `Greenfield`), and land exactly one VCS-recoverable corrective replacement. Ask before breaking out-of-scope consumers or mutating stored data.

- `Red` (verifier/build failing): replace the root broken structure behind the top failure, fail fast on interior invariants, migrate in-scope callers, and turn that verifier green (quarantine confirmed flakes explicitly, never delete silently).
- `Dark` (no tests/docs, opaque structure): map entry points/dependencies and write one path-grounded local architecture note.
- `Blue` (dual old/new implementations, `v2` paths, migration flags): migrate all in-scope callers onto the canonical implementation and delete the superseded path with zero shims.
- `Brown` (working, but compat shims/legacy debt with thin coverage): add one passing consumer-seam invariant test before demolition.

Revert completely and return `non-converged` if verification fails. Report diagnosed field with its one-fact evidence, single action taken, touched files, rollback ref, verifier output, and next cut.
