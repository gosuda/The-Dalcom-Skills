---
name: codeql-security-analysis
description: 'Use when building or reusing a CodeQL database, running CodeQL security analysis, or modeling project-specific sources and sinks. Not for manual vulnerability review: use security-review (mode: confirmed).'
---

# CodeQL security analysis

Build or resolve a real CodeQL database, enforce extraction quality and non-zero query resolution gates, run taint/data-flow analysis, and write all logs, validated data-extension YAMLs, `raw.sarif`, and deduplicated final SARIF inside one dedicated output directory (e.g., `<project-root>/.codeql-out`; target source stays untouched; delete output dir to roll back).

## Gated database, query, and SARIF pipeline

1. Create `<output>` first. Resolve an existing DB (`codeql resolve database <db>` matching target language) or build via `codeql database create` using the real build command for compiled languages (recording build command + exit code; halt `blocked` on build/resolve failure).
2. Enforce the DB quality gate: inspect extraction warnings and source file counts (`codeql resolve database`), halting `blocked` on zero extracted files, missing sources, or build errors.
3. Resolve explicit query suites (`codeql resolve queries <suite>`) and require `>0` queries. Validate any requested custom source/sink YAML models against the CodeQL data-extension schema before passing `--search-path` / `--additional-packs` (halting on schema errors).
4. Run `codeql database analyze <db> <suite> --format=sarif-latest --output=<output>/raw.sarif` (tuning `--threads` to RAM/CPU, logging stdout/stderr, and halting `blocked` with partials preserved on runtime error). Deduplicate/filter into final SARIF with ruleset metadata and state exact language/build coverage (never reporting an unexplained zero as clean).
