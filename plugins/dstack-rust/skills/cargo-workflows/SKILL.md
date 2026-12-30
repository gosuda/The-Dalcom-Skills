---
name: cargo-workflows
description: 'Use when managing Cargo workspaces, feature flags, build scripts, CI caching, dependency auditing, or Cargo.lock with Rust.'
---

# Cargo workflows

Configure and diagnose Cargo workspaces, additive features (`resolver = "3"` on edition 2024, Rust 1.100.1 default), `build.rs` rerun hygiene, CI caching, `nextest` (`>=0.9.152`), `forge audit` / `cargo-deny` (`0.22.3`), and lockfiles. Local named project/report edits only (VCS rollback). Run commands via `forge <cmd>` by default, falling back to plain `cargo` when `forge` is absent, fails `forge doctor`, shadows a needed `cargo-*` plugin, or runs LLVM-dependent sanitizer/fuzz/asm passes (consult `references/workspace-patterns.md` for manifest/CI templates).

## Workspaces, `build.rs`, CI cache, audits, and breaking cross-crate cutovers

- Workspaces & features: centralize `[workspace.package]` + `[workspace.dependencies]` (`version.workspace = true`, `edition.workspace = true`), use additive `dep:optional_dep` features, and prove `forge check --workspace`, `--no-default-features`, and `--all-features` (inspecting leaks via `forge tree -e features`). On cross-crate breaking signature cutovers, migrate every in-scope reverse consumer, test, feature combination, and target-gated caller atomically in the same change.
- `build.rs`, CI & tests: emit explicit `cargo:rerun-if-changed=` for every file/env input so `forge build` stays incremental. Cache `~/.forge/store` (`forge store path`, saved on default branch) or `~/.cargo/registry` + `target/` (`Swatinem/rust-cache@v2` / `actions/cache@v6` keyed on `Cargo.lock`, `[profile.release] incremental = false` when deterministic), and run `forge nextest run` with `nextest.toml` profiles.
- Audits & lockfiles: run `forge audit`, `forge deny check` (`deny.toml`), and `forge machete`. Track root `Cargo.lock` for binaries/apps and omit for libraries. If nested/vendored library crates fail `forge publish` with dirty `Cargo.lock` drift, prove `forge package --no-verify` in scratch, delete the tracked nested `Cargo.lock` (never root app `Cargo.lock`), add a hard manifest/release validation gate rejecting nested library lockfiles (never `.gitignore`), and verify `forge publish --dry-run --manifest-path <crate>/Cargo.toml`.
- Build/fingerprint isolation: compare dirty environments against clean shells (`env -u NAME ...` before assignments; source scenarios only in subshells without overriding `HOME`/Git identity), set BOTH private `--target-dir` AND `CARGO_BUILD_BUILD_DIR` when running concurrent compile probes so shared `build.build-dir` fingerprints never reuse `"fresh":true` artifacts, and diagnose byte vs inode (`df -i`) exhaustion on actual intermediate paths before redirecting run-owned dirs.

Return updated `Cargo.toml`/`build.rs`/CI/`nextest.toml`/`deny.toml` files, commands run, and verification/advisory output.
