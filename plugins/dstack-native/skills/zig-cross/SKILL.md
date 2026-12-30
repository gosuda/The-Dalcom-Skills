---
name: zig-cross
description: 'Use when building Zig or C for another platform with Zig: target triples, -mcpu features, zig cc cross-compiles, multi-target build.zig, bare-metal Cortex-M, or WebAssembly. Not GCC.'
---

# Zig cross-compilation

Cross-compile Zig and/or C sources (`zig build-exe`, `zig build`, `zig cc`) for foreign OS/CPU/ABI/bare-metal/Wasm targets (grounded on Zig 0.14.1; verify `zig version` and `zig build-exe --help` on newer releases), proving output formats via `file` inside a scratch directory with `ZIG_GLOBAL_CACHE_DIR` and `ZIG_LOCAL_CACHE_DIR` pointed inside that scratch directory (mutating zero project or `~/.cache/zig` files; route Rust cross-builds to `rust-cross`).

## Verified triples, explicit `-mcpu`, and `build.zig` matrices

1. Require `zig version`, target OS/arch/ABI (+ CPU, bare-metal linker script `-T linker.ld`, or macOS `--sysroot` SDK when Apple frameworks are needed). Compose `<arch>-<os>-<abi>` strictly from `zig targets` ZON lists (`.arch`, `.os`, `.abi`, `.libc`; e.g., `x86_64-linux-musl`, `aarch64-linux-gnu`, `arm-linux-gnueabihf`, `x86_64-windows-gnu`, `aarch64-macos-none`, `wasm32-freestanding`, `wasm32-wasi`, `thumb-freestanding-eabihf` + `-mcpu cortex_m4+vfp4`; load `references/zig-target-triples.md` for full triple/CPU tables).
2. Never use `-mcpu native` on cross builds: select `-mcpu baseline` or a verified `.cpus` entry (`x86_64_v3`, `x86_64+avx2+bmi2`, `cortex_a72`, `neoverse_n1`, `apple_m1`).
3. Build modes:
   - Zig/C CLI: `zig build-exe src/main.zig -target <triple> -mcpu <cpu> -O ReleaseFast`; C via `zig cc -target <triple> -O2 [-static] main.c -o out`.
   - Multi-target `build.zig`: loop `std.Target.Query`, resolve via `b.resolveTargetQuery(t)`, and emit distinct artifact names (`myapp-{arch}-{os}`) via `b.createModule`.
   - Freestanding / Wasm: supply `pub const panic = std.debug.FullPanic(panicFn);`, `export fn _start() void`, `-T linker.ld`, and zero OS-dependent `std` calls; Wasm browser `-target wasm32-freestanding -O ReleaseSmall --export=... -fno-entry` or `wasm32-wasi -O ReleaseSafe`.

Run a scratch proof build and return the verified triple, `-mcpu`, exact CLI / `build.zig` snippet, and `file` output confirming the target binary format.
