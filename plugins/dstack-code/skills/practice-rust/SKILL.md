---
name: practice-rust
description: 'Use when writing, reviewing, or refactoring Rust code under edition 2024 and current stable pins. Not for build tooling outside Cargo or for other languages.'
---
# Rust practice

Follow project pins and existing tools without unasked upgrades. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Before you write

Read the project's pins first: `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`, and `.cargo/config.toml`. The pinned toolchain and edition win: never raise either unasked, and work inside the pinned behavior.

Grounded on 2026-12-12 against Rust 1.100.1, Edition 2024, cargo-nextest 0.9.152. Forge 0.2.0 grounded on 2026-12-13.

## Run Cargo through forge

Type `forge` wherever you would type `cargo`. `forge` runs the real Cargo with the Forge backend and a shared build store, takes the same arguments, and passes `cargo-*` plugins through unchanged. `Cargo.toml`, `Cargo.lock`, and `.cargo/config.toml` keep their names and meaning.

`forge` is the default, not a requirement. Use plain `cargo` whenever `forge` does not work well for the task: it is not installed, `forge doctor` fails, a build or a test fails or behaves differently under it, or one of its built-ins (`audit`, `outdated`, `watch`, `bloat`, `dist`) shadows the Cargo plugin you need. Use plain `cargo` as well whenever the build needs LLVM: sanitizers, `cargo-fuzz`, control-flow protection flags, or an inspection of LLVM's own output.

Commands you run and commands you write into new scripts follow this default. An existing script or CI job that pins `cargo` changes only on request.

## Picks for new code

| Pick | Replaces | Why |
|---|---|---|
| `thiserror` in libraries, a typed error at each framework boundary, and `anyhow` elsewhere in binaries | `anyhow` everywhere in a binary | the boundary type is what `IntoResponse` (Axum) and `Serialize` (Tauri) require; `practice-axum` and `practice-tauri` own the boundary rows |
| `jiff` 1.1.1 for date and time | `chrono` 0.4 | `chrono` has no 1.x line; `jiff` is the maintained stable 1.x line |
| `forge nextest run` plus `forge test --doc` | `forge test` alone | per-test processes with timeout tracking; `nextest` does not run doc tests |
| `serde` derive with `sonic-rs` | `serde_json`, hand-rolled parsers | owner default: `sonic-rs` keeps the `serde` derive types and the `from_str`, `to_string`, and `json!` shapes, so write `sonic_rs::` paths and never `serde_json::` in new code |

## What changed

| Stale form | Current form | Since |
|---|---|---|
| A private uninhabited enum for an impossible error | Write `!`, as in `Result<T, !>`. `std::convert::Infallible` is an alias of `!` | 1.100 |
| Ignoring a `Result` from a generic function on a pre-2024 edition | Check the call. The never-type fallback changed from `()` to `!` | 1.100 |
| A hand-rolled rollback guard, or a struct with a manual `Drop` impl | `std::mem::DropGuard` over all-or-nothing mutation; call `DropGuard::dismiss` on success | 1.100 |
| Building a zero-sized value in `unsafe` code by hand | `std::mem::conjure_zst` | 1.100 |
| A new project with no publish cooldown | Set `global-min-publish-age` in `.cargo/config.toml`. Cargo skips versions published inside the window and reports what it held back. `forge install` ignores it, so pin install versions | 1.100 |
| Reading `Cargo.toml` as the list of used dependencies | `cargo::unused_dependencies` warns by default | 1.100 |
| No way to define a C-variadic function in Rust | `unsafe extern "C" fn f(args: ...)` with `VaList`; read arguments through `VaArgSafe` | 1.99 |
| `strip_prefix` paired with `strip_suffix` | `str::strip_circumfix` and `[T]::strip_circumfix` | 1.98 |
| Offset arithmetic to recover the range of a subslice | `str::substr_range` and `[T]::subslice_range` | 1.98 |
| A lossy guess at UTF-16 endianness | `String::from_utf16le` and `String::from_utf16be` | 1.98 |
| Matching `to_string()` output to assert an enum variant | `std::assert_matches!`, which also binds payloads | 1.96 |
| `extern "C" { ... }` | `unsafe extern "C" { ... }` | edition 2024 |
| `#[no_mangle]` | `#[unsafe(no_mangle)]` | edition 2024 |
| `let gen = 1;` | `let r#gen = 1;` or rename. Run `forge fix --edition` first; `keyword_idents_2024` rewrites `gen` for both editions | edition 2024 reserves `gen` |

## Check the work

On untrusted checkouts, inspect build/test scripts first and execute only with user consent or inside a credential-free sandbox.

Run the project scripts (`just`, `xtask`) when they exist. Otherwise each command must pass before the work is called done:

- `timeout 300 forge fmt --check`
- `timeout 600 forge clippy --workspace --all-targets --locked -- -D warnings`
- `timeout 900 forge nextest run` and `timeout 600 forge test --doc`

## Proving the build tested intended code

- Verify `cfg`/target/feature gates, confirm `rustup run <pin> rustc -Vv`, `cargo -V`, `rustfmt`, and `clippy` match exact recipe pins (using job-private `RUSTUP_HOME` only when authorized), and reject `running 0 tests` as proof.
- Isolate concurrent checkouts with private `CARGO_TARGET_DIR`, `CARGO_BUILD_BUILD_DIR`, and `TMPDIR` (checking blocks/inodes/quotas on `ENOSPC`/`SIGBUS` and testing `RUSTC_WRAPPER` unset on cache glitches; never purge shared caches or `pkill` by binary name).
- Confirm `Compiling <crate>` and the rebuilt test binary path (`clippy`/`check` never refresh test binaries; avoid `cp -p` mtime traps). On breaking signature/enum/error cutovers, enumerate and migrate all workspace, test, and feature-gated callers atomically and re-verify `Send`/`Serialize`/wire-format invariants.

## Reach for more only when

| File | Load when the task is |
|---|---|
| `references/coding-styles-and-idioms.md` | deciding between clone and borrow, whether to implement `Copy`, or iterator against loop |
| `references/clippy-and-linting.md` | answering a Clippy lint, suppressing one with `#[expect]`, or setting workspace lint configuration |
| `references/performance.md` | profiling Rust code after a profile or benchmark names it as the bottleneck |
| `references/errors-and-resilience.md` | designing an error hierarchy across crates, or testing error state invariants |
| `references/testing.md` | creating a test suite, a snapshot test, or a doc test, or isolating process-global state in tests |
| `references/generics-and-dispatch.md` | choosing generics against `dyn Trait` at an API boundary |
| `references/type-state-pattern.md` | moving an invalid-state check from runtime into types |
| `references/comments-versus-documentation.md` | writing doc comments for a public API or a `SAFETY` justification |
| `references/pointers-and-thread-safety.md` | choosing a pointer or sync primitive (`Rc`, `Arc`, `Mutex`, `OnceLock`), or proving `Send` and `Sync` |
| `references/retention-contracts.md` | writing a retention bound for a cache or retained heap memory |
| `references/json-boundaries.md` | changing a JSON representation on the wire |
| `references/common-failures.md` | diagnosing a hang, an empty nextest run, or a channel or shutdown stall |
| `references/security.md` | spawning a subprocess, adding a dependency, or touching the supply chain |
| `references/concurrency.md` | adding async tasks, channels, locks, blocking work, or cancellation |
| `references/versions-and-sources.md` | checking a pinned version, its release date, or its advisory status, or refreshing the grounding date |
