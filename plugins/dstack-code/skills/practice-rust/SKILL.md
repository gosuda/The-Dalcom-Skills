---
name: practice-rust
description: 'Use when writing, reviewing, or refactoring Rust code under edition 2024 and current stable pins. Not for build tooling outside Cargo or for other languages.'
---

# Rust practice

Grounded against Rust `1.100.1` (Edition 2024), `cargo-nextest` `0.9.152` (2026-12-12), and `forge` `0.2.0` (2026-12-13). Respect `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`, and `.cargo/config.toml` first—never raise pins/editions or rewrite existing `cargo` CI scripts unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## `forge` default and picks for new code

- Default to `forge` in place of `cargo` (shared build store, passes `cargo-*` through). Fall back to plain `cargo` when `forge` is absent, `forge doctor` fails, behavior diverges, built-ins (`audit`, `outdated`, `watch`, `bloat`, `dist`) shadow a needed plugin, or LLVM-direct tooling is used (sanitizers, `cargo-fuzz`, CFI flags, LLVM IR/asm inspection).
- Picks: `thiserror` in libraries + typed boundary errors (`IntoResponse` in `practice-axum`, `Serialize` in `practice-tauri`) + `anyhow` elsewhere in binaries; `jiff` `1.1.1` over `chrono` `0.4`; `forge nextest run` + `forge test --doc` (nextest skips doctests); `serde` derive with `sonic-rs` (`sonic_rs::` paths, never `serde_json::` in new code).

## Edition 2024 -> Rust 1.100 changes

| Stale | Current | Since |
|---|---|---|
| Custom uninhabited error enum / unchecked generic `Result` on pre-2024 edition | `!` (`Result<T, !>`; `Infallible` aliases `!`); check generic calls (`!` fallback replaced `()`) | 1.100 |
| Hand-rolled rollback `Drop` struct / manual `unsafe` ZST construction | `std::mem::DropGuard` (`DropGuard::dismiss`) / `std::mem::conjure_zst` | 1.100 |
| No publish cooldown / unused `Cargo.toml` deps | `.cargo/config.toml` `global-min-publish-age` (pin `forge install` versions explicitly); `cargo::unused_dependencies` warns by default | 1.100 |
| Rust-defined C-variadics / prefix+suffix strip / offset subslice math / guessed UTF-16 / `to_string()` enum asserts | `unsafe extern "C" fn f(args: ...)` (`VaList` + `VaArgSafe`, 1.99); `strip_circumfix`, `substr_range`/`subslice_range`, `String::from_utf16{le,be}` (1.98); `std::assert_matches!` (1.96) | 1.96..1.99 |
| `extern "C"` / `#[no_mangle]` / `let gen = ...` | `unsafe extern "C"` / `#[unsafe(no_mangle)]` / `r#gen` or rename (`forge fix --edition`) | Edition 2024 |

## Verify and build-proof discipline

Consent or credential-free sandbox required on untrusted checkouts. Prefer project `just`/`xtask`, else:

```sh
timeout 300 forge fmt --check && timeout 600 forge clippy --workspace --all-targets --locked -- -D warnings
timeout 900 forge nextest run && timeout 600 forge test --doc
```

- Prove target execution: verify `cfg`/feature/target gates, list tests with matching flags, reject `running 0 tests`, and match `rustup run <pin> rustc -Vv` release+commit against active `rustc`/`cargo`/`rustfmt`/`clippy` on `PATH` (use job-private `RUSTUP_HOME` if recovering pinned components; never touch global `rustup` overrides).
- Isolate outputs: assign per-checkout private `CARGO_TARGET_DIR`, `CARGO_BUILD_BUILD_DIR`, and `TMPDIR` on storage with verified free blocks/inodes/quota (never purge shared caches or `pkill` by name). On cache/wrapper or `.llvm.` hidden-symbol glitches, test once with `RUSTC_WRAPPER` unset and fresh private target dirs before editing code.
- Defeat stale fingerprints: avoid `cp -p`; verify `Compiling <crate>` and the rebuilt test binary's `Running` path + `.fingerprint/<crate>-<hash>/invoked.timestamp` (`clippy`/`check` never refresh test binaries). On signature/type/enum moves, migrate all workspace + gated callers, recheck `Send`/`Serialize`/wire round-trips, and compare unexpected failures against an isolated unchanged baseline under identical flags.

## References

Load `references/{coding-styles-and-idioms,clippy-and-linting,performance,errors-and-resilience,testing,generics-and-dispatch,type-state-pattern,comments-versus-documentation,pointers-and-thread-safety,retention-contracts,json-boundaries,common-failures,security,concurrency,versions-and-sources}.md` as needed.
