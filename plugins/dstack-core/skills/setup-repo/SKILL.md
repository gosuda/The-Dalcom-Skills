---
name: setup-repo
description: 'Use when setting up a repository natively with deterministic .gitignore blocks, pre-commit hooks wired strictly to declared repository gates, and grounded REVIEW.md / CONTRIBUTE.md rules enforcing anti-slop, anti-spaghetti, and offensive breaking-driven defaults.'
---

# Set up a repository natively

Configure a Git repository (`git rev-parse --show-toplevel`) so `.gitignore`, local pre-commit hooks, and `REVIEW.md` / `CONTRIBUTE.md` enforce anti-slop, anti-spaghetti, and offensive breaking-driven defaults by construction. Local reversible writes at repo root only; merge without clobbering user rules or legal notices; never run global installs or invent undeclared linters/checkers.

## 1. Deterministic `.gitignore`
- Snapshot existing `.gitignore` to `/tmp/gitignore-snapshot-<UTC>.bak` and capture `git status --short --untracked-files=all` (`?? ` count excluding `.gitignore`).
- Detect `gitignore.io` keys at depth 0-2 (`tsconfig*.json`/`package.json`->`node`, `pyproject.toml`/`requirements.txt`/`setup.*`/`Pipfile`->`python`, `Cargo.toml`->`rust`, `go.mod`->`go`, `dune*`/`*.opam`->`ocaml`, `pom.xml`/`build.gradle*`->`java` [`+kotlin` with `settings.gradle.kts`+Kotlin], `CMakeLists.txt`->`cmake,c++`, `Gemfile`/`*.gemspec`->`ruby`, `composer.json`->`composer`); fetch `https://www.toptal.com/developers/gitignore/api/<sorted-keys>` via `curl -sf --max-time 10` (stop untouched on network failure).
- Present grouped untracked dirs/extensions for empirical user selection (rejecting `..`, absolute paths, and `.gitignore`), merge the 4 anchored blocks (`# === LANGUAGE TEMPLATES ===`, `# === AI TOOLING ===`, `# === IDE / EDITOR ===`, `# === EMPIRICAL ===`) deduplicating patterns while preserving user content, write on approval, prove idempotency on a second in-memory pass, and report before/after untracked counts.

## 2. Native pre-commit hook
- Inspect `core.hooksPath`, `.git/hooks/pre-commit`, lockfiles, and task manifests. Keep a working native hook or extend the single existing hook manager (stop and report if multiple managers conflict; ask before replacing live hooks or proposing a stack for a check-free repo).
- When adding a manager, install locally via the repo's own package toolchain only (e.g., Lefthook for pnpm/Bun/Go, `prek` for Python/Rust/OCaml) and wire **only** commands declared in repo manifests/Justfile/Makefile. Run all-files check clean, inject one temporary scratch violation to prove the hook blocks/repairs (reporting `proof unavailable` if unsafe), and restore the worktree clean.

## 3. Grounded `REVIEW.md` and `CONTRIBUTE.md`
- Sample real source, consumers, boundaries, and existing policy files (checking inbound links/anchors before moving headings). Write `REVIEW.md` / `CONTRIBUTE.md` only when repo-specific grounded invariants exist.
- Enforce three defaults tied to runnable repo checks: (a) anti-slop (zero dead code, commented-out blocks, TODO/debug residue, duplicate logic, or weak/mock/snapshot tests), (b) anti-spaghetti (acyclic explicit module boundaries, zero vacuous pass-through layers), and (c) offensive breaking-driven minimalism (parse at boundary, fail fast on interior invariants, excise superseded paths/compat shims/deprecation aliases with atomic caller migration, zero explanatory comment crutches).

Report `.gitignore` diff/counts/snapshot, hook path + violation-probe proof, written policy files with read sources, and rollback commands (or `blocked` cause).
