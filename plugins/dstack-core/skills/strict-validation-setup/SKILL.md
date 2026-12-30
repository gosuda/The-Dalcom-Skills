---
name: strict-validation-setup
description: 'Use when a user invokes a strict-mode validation or verifiable-goals loop setup. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Strict validation setup

Configure ecosystem strict validation, ensure one stable `AGENTS.md` pointer, scaffold `.agent-tasks/<task-id>/GOALS.md`, and write one unconditionally failing test per observable criterion in a single atomic reversible local write set. Runs one read-back verification pass and stops (zero project-wide runs, zero `CLAUDE.md` reads/writes, zero dependency installs or remote mutations).

## Refusals and atomic execution

Refuse with zero net writes on: `no-supported-manifest`, `multiple-ecosystems`, `unsupported-ecosystem` (only root `tsconfig.json` TypeScript, `pyproject.toml` Python, `Cargo.toml` Rust, `go.mod` Go, or `dune-project`/`*.opam` OCaml are supported; bare `package.json` JS, C++, JVM, and framework-only setups refuse), `config-conflict` (unless explicit per-key overwrite is authorized), `config-shape-unsupported`, `goal-not-observable`, `test-framework-missing` (infer only existing `vitest`/`jest`/`node:test`, `pytest`/`unittest`, Rust/Go built-ins, or `alcotest`/`ounit2`/Dune cram), `task-test-location-unsupported` (if `.agent-tasks/<id>/tests` isn't compiled/run by existing setup), `agents-task-content` (if `AGENTS.md` holds task-specific criteria), or `task-path-conflict`. Snapshot prior bytes and roll back completely on `write-failed` or `verification-mismatch`.

1. Derive `<task-id>` (`task-<12-hex-sha256(goal)>` or validated `^[a-z0-9][a-z0-9-]{0,63}$`) and merge idempotent strict keys from `references/{typescript,python,rust,go,ocaml}.md`.
2. Ensure `AGENTS.md` carries `Per-task goals live in .agent-tasks/<task-id>/GOALS.md.` with zero task-specific rules.
3. Derive semantic-slug observable criteria (no coded `SC-01` prefixes), write `.agent-tasks/<task-id>/GOALS.md` (`## Goal`, `## Success criteria`, `## Verification`, `## Boundaries`), and write one unconditionally failing test (`"Unmet: <criterion purpose>"`, never skip/todo/pass) per slug under `.agent-tasks/<task-id>/tests/`.
4. Parse config, recompute merge byte-identity, and read back `GOALS.md`, tests, and `AGENTS.md` once to confirm exact compliance.
