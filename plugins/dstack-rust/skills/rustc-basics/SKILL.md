---
name: rustc-basics
description: 'Use when selecting RUSTFLAGS, configuring Cargo profiles, tuning release builds, reading assembly or MIR output, understanding monomorphization, or diagnosing compilation errors.'
---

# rustc basics

Recommend and verify Cargo workspace profiles, `-C` `RUSTFLAGS`, IR/assembly emission commands, and monomorphization/binary-size optimizations against the installed `rustc` (`rustc -C help`, `--print target-list`, `--print target-features --target <triple>`, `--print cfg`, `rustc --explain EXXXX`). Read-only chat output (consult `references/rustflags-profiles.md` for `-C` flags, profile inheritance, per-package overrides, and linkers).

## Profiles, target features, codegen inspection, and size

- Build modes & workspace-root profiles (member `Cargo.toml` `[profile.*]` blocks are ignored): `forge check` (fast typecheck), `forge build`, `forge build --release`. Tune `[profile.release]` via `opt-level` (`3` speed, `"s"`/`"z"` size), `lto` (`"thin"` or `true` fat), `codegen-units = 1`, `panic = "abort"`, `strip = "symbols"`, and `debug` (`false` or `1` line tables).
- `RUSTFLAGS`: prefer portable microarchitecture baselines (`-C target-cpu=x86-64-v3`) for distributed binaries, warning that `-C target-cpu=native` faults on older CPUs; persist in `.cargo/config.toml` `[build] rustflags` only when permanent.
- Inspecting LLVM output & bloat (use plain `cargo` when inspecting LLVM-shipped code rather than the default Forge backend): single-fn asm via `cargo asm --release 'crate::mod::fn'` (`cargo-show-asm`), crate-wide `rustc --emit=asm|mir|llvm-ir -C opt-level=3 src/lib.rs`, monomorphization bloat via `cargo llvm-lines --release` (mitigating via non-generic inner functions or `dyn Trait`), and binary size via `forge bloat --release --crates` / `-n 20`.

Return toolchain-verified `[profile.*]` blocks, `RUSTFLAGS`, inspection commands, or error explanations, dropping and noting any rejected flag.
