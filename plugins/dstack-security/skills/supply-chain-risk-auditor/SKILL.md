---
name: supply-chain-risk-auditor
description: 'Use when assessing npm, PyPI, or Go dependency supply-chain risk, with lockfile-absent paths marked unassessable. Not for remote or irreversible changes.'
disable-model-invocation: true
---

# Supply chain risk auditor

Audit npm (`package.json`), PyPI (`requirements.txt` / `pyproject.toml`), or Go (`go.mod`) dependencies against official ecosystem advisory feeds (`references/ecosystem-queries.md`: `npm audit --json`, OSV, `vuln.go.dev`), writing `findings.json` and `report.md` to an output directory outside the target repository (delete both files to roll back). Never install, build, import, execute, or read source of the target project or its dependencies.

## Exact version pinning, three-state classification, and dual artifacts

1. Detect manifest (writing empty `findings.json` with zero counts + absent-manifest `report.md` if unrecognized). Parse direct dependencies (`dependencies`+`devDependencies`, `[project.dependencies]`/`[tool.poetry.dependencies]`, non-`// indirect` `go.mod` `require`s) and resolve exact + transitive versions when a lockfile (`package-lock.json`, `poetry.lock`, `Pipfile.lock`, `go.sum`) exists; without a lockfile, evaluate direct constraints and mark all transitive / `// indirect` packages `unassessable` (`reason: "no-lockfile"`).
2. Query the single authoritative feed in `references/ecosystem-queries.md` per direct/resolved package (Go modules absent from a `200` `vuln.go.dev/index/modules.json` fetch are `assessed-clean`; index `404`/timeout/rate-limit -> `unassessable` `"network-failure"`, bad payload -> `"malformed-response"`).
3. Classify every package BEFORE applying `severity_floor` (default `medium`): `assessed-clean`, `assessed-flagged`, or `unassessable` (keeping below-floor hits `assessed-flagged` under `suppressed_by_floor` and never suppressing missing-severity advisories).
4. Write `findings.json` (`{dependencies: [{name, version, ecosystem, direct, state, reason, advisories: [{advisory_id, affected_range, severity, fixed_versions, patchable}]}], summary: {total, assessed_clean, assessed_flagged, unassessable, severity_floor, suppressed_by_floor, patchable, unpatchable}}`) and `report.md` separating measured coverage/advisories/unassessable gaps from prioritized `CRITICAL..LOW` remediation advice.
