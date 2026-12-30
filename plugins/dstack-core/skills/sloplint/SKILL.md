---
name: sloplint
description: 'Use when running sloplint, interpreting its JSON or agent diagnostics and exit codes, or repairing reported code-quality and slop defects without weakening gate thresholds. Not for other linters.'
---

# Sloplint

Run [sloplint](https://github.com/gosuda/sloplint) read-only unless repairs are authorized; never auto-install binaries or weaken thresholds/baselines.

1. Resolve root (`--root`, `--config` dir, nearest `sloplint.toml`/`.git`, else cwd), read existing CI/runner flags and `sloplint.toml`, check `sloplint --version` / `sloplint rules [ID]`, and run `sloplint check --format json [PATHS...]` (or `--format agent`) from the root while preserving raw exit codes (`0` gate passed, `1` finding/skipped-file gate failed, `2` usage/config error, `3` I/O error; `meta/parse-error` and `meta/custom-cap` indicate incomplete analysis, never cleanliness).
2. On authorized repairs, fix root data flow and offensive invariants directly—delete dead code, shims, and redundant wrappers rather than shifting complexity or weakening `sloplint.toml`/baselines. Add `sloplint-allow(RULE): <invariant>` (or `-file`) only for explicitly user-approved false positives; run `sloplint init`/`baseline` only when requested.
3. Re-run the exact original root scan plus native behavioral gates and report command, version, exit status, remaining findings, skipped files, and verifier proof.
