---
name: rust-security
description: 'Use when auditing Rust dependencies for vulnerabilities, enforcing license and source policies with cargo-deny, reviewing RUSTSEC advisories, or fuzzing and testing unsafe code for security. Not for reviewing unsafe-block invariants: use rust-unsafe.'
---

# Rust security

Audit a Rust workspace's dependency advisories, license/source/ban policies, FFI boundaries, fuzzing coverage, and Miri soundness strictly read-only, returning findings, config snippets, commands, and prioritized remediations in chat without modifying repository source.

## Supply-chain, FFI, fuzzing, and Miri audit steps

1. `Advisories & supply chain`: run `forge audit` (`--deny-warnings` in CI, `--json`, `--lockfile <path>`; use `cargo-audit@0.23.0` `cargo audit --format sarif` when SARIF is required), `forge fetch --locked`, `forge tree -d` (duplicates), `cargo-machete` (unused deps), and `forge vet`. Classify RustSec hits (`vulnerability`, `unmaintained`, `unsound`) and require upgrades, replacements, or documented rationale (never bare ignores).
2. `Policy (cargo-deny@0.22.3)`: run `forge deny check [advisories|licenses|bans|sources|all]` against `deny.toml` (`yanked = "deny"`, `unmaintained = "workspace"`, explicit SPDX `allow`, `wildcards = "deny"`, crate replacements, `unknown-registry = "deny"`, `unknown-git = "deny"`).
3. `FFI, fuzzing & Miri`: audit every `extern "C"` boundary for null/length/alignment/panic containment; plan LLVM `cargo fuzz run --sanitizer address <target>` campaigns with seed corpora/dictionaries (noting short clean runs never prove absence of bugs); and run `forge +nightly miri test` (`MIRIFLAGS="-Zmiri-disable-isolation -Zmiri-backtrace=full"`, stubbing unsupported FFI via `#[cfg(miri)]`).

Return categorized vulnerabilities/policy/FFI findings, `deny.toml`/CLI commands, fuzz+Miri plan, and prioritized remediation order.
