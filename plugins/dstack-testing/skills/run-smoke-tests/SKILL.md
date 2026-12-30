---
name: run-smoke-tests
description: 'Use when asked to run smoke tests or verify a local build, applying only minimal unblocking fixes. Not for iterative bug fixing.'
disable-model-invocation: true
---

# Run smoke tests

Run the project's conventional (or user-named) smoke target on explicit human invocation, classify honestly, and apply at most one minimal single-cause unblocking fix before rolling back on persistent red. Local-only (zero VCS-history, credential, deploy, or remote mutations).

## Execution, four-way classification, and single-fix rollback

1. Record branch + `HEAD` rollback anchor (halt immediately if working tree is dirty before starting) and verify the smoke target exists in `Makefile`, `package.json`, `Cargo.toml`, `pyproject.toml`, or equivalent (`target-missing` naming checked manifests if absent).
2. Run the smoke target capturing stdout, stderr, and exit code (halting immediately if the build step fails). Classify against declared flake/quarantine lists (marking flake-suspect unknown when none exist): exit `0` + empty stderr -> `pass`; exit `0` + stderr warnings -> `pass-with-warnings`; non-zero on declared flaky target -> `flake-suspect`; non-zero otherwise -> `fail`.
3. On `fail` or `flake-suspect` with one obvious single-line root cause (missing import, typo, broken symlink, bad env var), apply that minimal fix without widening scope and rerun once. If rerun fails, widens scope, or disagrees across identical code (`non-converged`), revert every edit back to the anchor.
4. Return `SMOKE <final-classification>` (`pass` only when the final run exits `0`), run count, `HEAD` rollback anchor, applied diffs, and `reverted` boolean.
