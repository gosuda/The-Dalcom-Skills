---
name: deps-upgrade
description: 'Use when dependency versions in manifests and lockfiles must be selected and landed: batching upgrades for CVEs, a major release, forced compatibility, or a scheduled or vulnerability-triggered sweep. Not for repairing open PRs (conflicts, review comments, CI failures, or security fixes already on the branch): use grill-core.'
---

# Batching dependency upgrades

Land attributable, concern-atomic local dependency upgrades across manifests, lockfiles, and caller migrations with pre/post lockfile snapshots and CVE scans. Zero remote writes or feature work; major bumps require explicit runtime human approval. Open-PR repairs route to `grill-core`.

## 1. Preconditions, baseline, and inventory

Freeze in-scope ecosystems, paths, tier ceiling (`patch`, `minor`, `major`), and allow/blocklists from operator directives (ask one question if missing; refuse high-churn feature branches, freeze/incident windows, or non-dependency refactors). Verify required toolchains and CVE scanners via `command -v` (missing outdated-scanner drops only that family; missing CVE scanner or red baseline suite stops before any edit). Record pre-campaign `HEAD` SHA, snapshot all lockfiles outside the tree, and enumerate exact manifest/lockfile filenames (`Cargo.toml`/`Cargo.lock`, `pyproject.toml`/`poetry.lock`/`requirements*.txt`, `package.json`/`pnpm-lock.yaml`/`package-lock.json`/`yarn.lock`, `go.mod`/`go.sum`, `pom.xml`/`build.gradle*`/`libs.versions.toml`/`gradle.lockfile`, `*.opam`/`opam.locked`, `Gemfile*`, `mix.exs`, `composer.json`, `flake.nix`, etc.).

## 2. Scan, bin, and land upgrades

Run per-family outdated and audit tools (`forge outdated`/`forge audit`/`forge update`, `poetry`/`pip-audit`/`pip-compile`, `pnpm`/`npm audit`, `go list -u -m all`/`govulncheck`/`go mod tidy`, `gradle`/`mvn`, `opam`), bin within ceiling, and keep every committed bin green (reverting and isolating single-package offenders on failure):
- Patches: one lockfile-only batch, full suite green, commit `chore(deps): patch sweep` (always commit lockfiles).
- Minors: read minor CHANGELOGs, run suite + smoke checks, commit `chore(deps): minor sweep`.
- Majors (one per commit, human-approved): read primary upstream `CHANGELOG.md`/`MIGRATION.md` first (mandatory), enumerate removed/changed APIs via `git grep -n -F` and `ast-grep`, check runtime/peer matrix, license, and SBOM diff, migrate in-scope callers cleanly without suppressing deprecation/audit errors (deferring and reporting majors that demand out-of-scope architecture breaks), benchmark hot paths with `hyperfine`, run full + adversarial suites, and commit `chore(deps)!: bump <pkg> <old>-> <new>`. Verify unused-dep removals beyond text grep (macros, features, aliases, runtime loads).

## 3. Structural lockfile audit and re-scan

Diff pre/post lockfile snapshots structurally (e.g., `difft`) for transitive churn, rerun family CVE scanners without `--force` auto-fixers (recording newly surfaced CVEs as findings), and emit terminal `done` or `blocked` report: commits, package tiers/versions, bin checks, major migration notes, license/SBOM churn, lockfile audit, post-upgrade CVE scans, sweep dispositions (`verified` vs `deferred` + reason), and follow-ups.
