---
name: setup-repo
description: 'Use when the user asks to set up a repository: deterministic gitignore, repository-native pre-commit hooks, or REVIEW.md and CONTRIBUTE.md rules that enforce anti-slop, anti-spaghetti, and offensive-minimalism defaults. Single owner for repository setup. Not for one-off code reviews, PR feedback, or general documentation.'
---

# Set up a repository natively

Configure deterministic `.gitignore` blocks, repository-native pre-commit hooks, and evidence-grounded `REVIEW.md` and `CONTRIBUTE.md` rules inside `git rev-parse --show-toplevel` (stop if not a git repo). All writes stay local, merge-preserving, and reversible; ask before replacing live hooks, running package installs, or touching anything outside the repo root, and never install undeclared linters/formatters or global tools.

## 1. Clean-by-construction defaults

Ground every configured check and written rule in actual manifests, scripts, configs, and consumer paths read from the repository:
- Anti-slop: zero dead code, unused exports, commented-out blocks, TODO/placeholder residue, debug prints, or duplicate logic, enforced only via checks the repo already declares.
- Anti-spaghetti: explicit module visibility (`internal/`, `pub(crate)`, workspace boundaries), acyclic dependencies, and zero vacuous pass-through layers.
- Offensive minimalism: clean cutovers migrating all callers with zero compatibility shims, deprecation aliases, or speculative abstractions.

## 2. Deterministic `.gitignore`

1. Snapshot untracked paths (`git status --short --untracked-files=all` starting `?? `, excluding `.gitignore`) and back up any existing `.gitignore` to `/tmp/gitignore-snapshot-<UTC-YYYYMMDDTHHMMSSZ>.bak` (stop if backup fails).
2. Detect depth 0-2 manifests (`tsconfig*.json`/`package.json` -> `node`; `pyproject.toml`/`requirements.txt`/`setup.*`/`Pipfile` -> `python`; `Cargo.toml` -> `rust`; `go.mod` -> `go`; `dune*`/`*.opam` -> `ocaml`; `pom.xml`/`build.gradle*` -> `java` [`java,kotlin` with `settings.gradle.kts` + Kotlin]; `CMakeLists.txt` -> `cmake,c++`; `Gemfile`/`*.gemspec` -> `ruby`; `composer.json` -> `composer`). When non-empty, fetch `https://www.toptal.com/developers/gitignore/api/<sorted-keys>` via `curl -sf --max-time 10` (stop leaving `.gitignore` untouched on network error).
3. Group untracked paths by top-level directory or root extension and ask which normalized `dir/` or `*.ext` patterns to include in `# === EMPIRICAL ===`.
4. Merge four ordered managed blocks preserving all outside user content and first-seen duplicate patterns: `# === LANGUAGE TEMPLATES ===`, `# === AI TOOLING ===` (`.claude/settings.local.json`, `.cursor/`, `.windsurf/`, `.aider.chat.history.md`, `.aider.input.history`), `# === IDE / EDITOR ===` (`.idea/`, `.vscode/*` keeping `extensions/settings/tasks/launch.json`, `*.swp`, `*.swo`, `*~`, `.DS_Store`, `Thumbs.db`), and `# === EMPIRICAL ===`. Preview the diff, write on approval, verify a second in-memory pass is byte-identical (restoring backup on mismatch), and recount untracked files.

## 3. Native pre-commit hook

Inspect manifests, lockfiles, and effective hook path (`git config --get core.hooksPath` or `.git/hooks/pre-commit`). Keep an existing working native hook, extend a single existing hook manager, or stop and report if multiple managers conflict. When a manager is needed, install locally with the repo's own package manager (`lefthook` for pnpm/Bun/Go; `prek` for Python/Rust/OCaml), wiring only declared test/lint/typecheck/format commands (`pass_filenames: false` for whole-repo commands). Run the all-files hook check to green, then inject one temporary reversible violation in a scratch covered file to prove the hook exits non-zero (or auto-repairs), restore the scratch file, and re-verify clean (reporting `proof unavailable` if no safe violation can be injected).

## 4. Evidence-grounded `REVIEW.md` and `CONTRIBUTE.md`

Write `REVIEW.md` and `CONTRIBUTE.md` at the repo root (never substituting `CONTRIBUTING.md`, and writing neither if no repo-specific invariants exist) by merging grounded repo invariants without clobbering existing rules, legal notices, inbound doc anchors, or AI policies:
- `REVIEW.md`: firm, evidence-cited findings naming invariant, consumer impact, `file:line`, and runnable check across slop, boundary/cycle, and shim/abstraction regressions, rejecting weak/snapshot/source-text test padding.
- `CONTRIBUTE.md`: contract-first full-caller cutovers, self-explanatory code (comments restricted to required `SAFETY`, missing-type public module contracts, or load-bearing external IDs), semantic names, and fault-detecting behavioral tests. Verify every referenced command exists in repo manifests/scripts.

## Output

Report `.gitignore` untracked counts/diff/backup path, hook manager and effective hook path with all-files and failing-probe proof ( plus rollback command), written `REVIEW.md`/`CONTRIBUTE.md` merges and conflicts, and every file read (or exact `blocked` cause with restored state).
