# Documentation drift issue taxonomy

Classification and safe-fix contract for `sync-docs`. Exclude `versioned_docs/`, `[tests/]fixtures/`, `generated/`, `dist/`, `build/`, `coverage/`, `vendor/`, `node_modules/`, `.git/`, `.cache/`, `.turbo/`, `.next/`, `.venv/`, and historical `CHANGELOG.md` sections unless explicitly scoped (still check `CHANGELOG.md` for `## [Unreleased]`; start live discovery at `README.md`, root `*.md`, and `docs/**/*.md`).

## 1. Issue record and 10-type taxonomy

Record JSON: `{"type", "severity": "HIGH|MEDIUM|LOW", "certainty": "HIGH|MEDIUM|LOW", "file", "line": <int|"?">, "term", "changedCode", "safeFix": <bool>, "reasonFlagOnly": <str|null>}` (use `"?"` only for whole-file drift; never auto-fix `LOW` certainty or `safeFix: false` types, which require non-empty `reasonFlagOnly`).

| Issue | Certainty | Safe-fix | Detection & action |
|---|---:|---:|---|
| `version-mismatch` | HIGH | Yes | Manifest semver (`package.json` `.version`, `Cargo.toml` `[package].version`, `pyproject.toml` `[project].version`, `setup.cfg`) disagrees with clearly labeled package/install/badge semver in live docs (never touch dates, ports, `v1` API paths, or third-party tags) -> replace exact semver. |
| `missing-unreleased-changelog` | HIGH | Yes | Existing `CHANGELOG.md` lacks `## [Unreleased]` bullet for user-visible branch changes (`feat`/`fix`/`perf`/`refactor`/`breaking`/public API; never create a missing `CHANGELOG.md` or edit past releases) -> insert evidence-backed bullet under `## [Unreleased]` (using existing `### Added|Changed|Fixed|Removed` if present). |
| `removed-export` | HIGH (AST/LSP/graph) / MED (regex) | No | Deleted/renamed symbol absent from `HEAD` exports (`git show <base>:<file>` + codegraph/`ast-grep`) still cited in docs -> flag `file:line` + source file without guessing replacement. |
| `changed-import-path` | HIGH (1:1 rename) / MED | No | Fenced/prose `from '...'`/`require('...')` references moved/deleted module path -> flag old + exact new path without auto-editing examples. |
| `stale-code-example` | MED (HIGH if dead symbol/path) | No | Fenced block cites changed file, export, CLI flag, config key, or package -> flag block start line + token for semantic human edit. |
| `undocumented-public-export` | MED | No | Changed public export (excluding `_private`, tests, `internal|private|utils|helpers/`, `index|main|app|server|cli|bin`, internal framework configs) has zero word-bound live-doc mentions -> flag `file:line`. |
| `docs-describe-dead-code` | MED/HIGH | No | Documented symbol has zero reachable callers (codegraph or declaration-only `git grep -n`) -> flag doc line + dead-code proof. |
| `doc-drift` | LOW | No | Live doc has zero coupling to current files/imports/exports/CLI flags/packages alongside recent code divergence -> flag whole file (`line: "?"`). |
| `documents-wrapper` | MED | No | Documented symbol is a 1-call passthrough wrapper with no domain logic -> flag overdocumented wrapper. |
| `dead-doc` | LOW/MED | No | Doc cites only deleted files, removed commands, or retired packages -> flag for removal/rewrite. |

## 2. Shell/AST fallback recipes and severity/certainty calibration

```bash
git diff --name-status --find-renames "origin/${base:-main}"...HEAD   # fallback HEAD~5..HEAD; R old new = removed old + changed new
git grep -n -- '<basename-or-modulePath>' README.md CHANGELOG.md docs/ '*.md'
ast-grep --pattern 'export function $NAME($$$)' --lang ts src         # or export class / export const / pub fn
git grep -nE '(version|Version|@)[[:space:]:="'"'"']*[0-9]+\.[0-9]+\.[0-9]+' -- README.md docs/ '*.md'
```

- Severity: `HIGH` (broken public API, wrong install version, missing release changelog), `MEDIUM` (stale examples/imports needing semantic edit), `LOW` (weak coupling/missing mention).
- Certainty: `HIGH` (codegraph/LSP/AST/diff proof + exact doc line), `MEDIUM` (syntax/manifest signal with ambiguous intent), `LOW` (heuristic coupling only).
