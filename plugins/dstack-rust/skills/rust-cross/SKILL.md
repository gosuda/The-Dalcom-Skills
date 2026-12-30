---
name: rust-cross
description: 'Use when building Rust binaries for a different target architecture or OS, using cross or cargo-zigbuild, configuring .cargo/config.toml, or targeting embedded bare-metal.'
---

# Rust cross-compilation

Configure and verify Rust cross-compilation across CPU/OS/ABI/bare-metal targets (`rustup target add <triple>`, `.cargo/config.toml`, `Cross.toml`, `Cargo.toml`). Local config/target writes only (`rustup target remove <triple>` + VCS rollback; consult `references/cross-targets.md` for unfamiliar triples).

## Driver selection, `.cargo/config.toml`, and honest verification

1. Resolve exact `<triple>` (confirming `rustup target list --installed`) and pick the driver:
   - `cross build --target <triple>` (hermetic Docker; add `Cross.toml` `pre-build` packages for C deps).
   - `forge zigbuild --target <triple>` (`cargo-zigbuild` + Zig; append `.2.17` etc. for older glibc targets).
   - `forge build --target <triple>` with explicit `[target.<triple>]` `linker`, `runner`, and `rustflags` (e.g., `["-C", "target-feature=+crt-static"]` for static musl; bare-metal runner/probe/QEMU; note `-pc-windows-gnu` is not MSVC coverage, and `cargo-xwin` requires prior user acceptance of Microsoft SDK/CRT licenses).
2. Gate target-specific helpers/tests accurately without suppressing failing tests behind broad `#[cfg]`/lint allows.
3. Verify output format with `file` / `readelf -h` / `objdump -f` and state the exact verification level reached (`typecheck`, `linked`, or `executed` on hardware/emulator) without claiming native runtime parity from cross-linking alone.
