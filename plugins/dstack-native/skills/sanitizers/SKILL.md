---
name: sanitizers
description: 'Use when building, running, or interpreting ASan, UBSan, TSan, MSan, LSan, HWASan, or Miri for native or Rust code, including memory-corruption debugging, unsafe-code validation, and sanitizer CI wiring. Not for fuzz target setup: use fuzzing.'
---

# Sanitizers and Miri

Catch and map C/C++ and Rust memory, concurrency, and UB defects in `build/run` mode (instrumented builds, fuzzer ASan wiring, Miri, verified suppressions, and requested CMake/Cargo/CI configs) or `interpret report` mode (parse supplied sanitizer/Miri output to defect class, stacks, and `file:line` with zero builds or reruns). Keep writes local and reversible (ask before `rustup component add rust-src miri --toolchain nightly`, recording prior `rustup` state and never auto-installing missing toolchains; note Linux has full sanitizer support while macOS/Windows vary).

## Tool selection, instrumentation, and Miri execution

| Defect class | Tool & build/run flags |
|---|---|
| OOB (heap/stack/global), UAF, double-free, leaks | `ASan` + `LSan`: `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -g -O1` (`ASAN_OPTIONS=verbosity=1:detect_leaks=1:abort_on_error=1`; add `-rss_limit_mb=0` / `AFL_USE_ASAN=1 -m none` / `detect_leaks=0` when running existing fuzzers due to ~20 TB virtual reservation; `fuzzing` owns new harnesses) |
| Signed overflow, null/misaligned deref, bad shift/cast | `UBSan`: combine with ASan (`UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1`) |
| Data races (isolated build) | `TSan`: `clang -fsanitize=thread -g -O1` (`TSAN_OPTIONS=halt_on_error=1`) |
| Uninitialized reads (Clang, all linked deps instrumented) | `MSan`: `clang -fsanitize=memory -fsanitize-memory-track-origins=2 -fno-omit-frame-pointer -g -O1` (`MSAN_OPTIONS=halt_on_error=1`) |
| ARM64 low-overhead heap / stack tagging | `HWASan` (`-fsanitize=hwaddress`) / `MemTag` (`-fsanitize=memtag-stack -march=armv8a+memtag`); kernel uses `CONFIG_KASAN=y` |
| Rust compiler sanitizers (LLVM required -> plain `cargo`) | `RUSTFLAGS="-Z sanitizer=<tool>" cargo +nightly test -Zbuild-std --target <triple>` (add `-Z sanitizer-memory-track-origins` for MSan; isolate immutable/run-owned sysroots and `CARGO_TARGET_DIR` under concurrent toolchain replacement) |
| Rust UB, provenance, stacked/tree borrows, `MaybeUninit`, transmutes | `Miri`: `forge +nightly miri test` (`MIRIFLAGS="-Zmiri-strict-provenance"`, `-Zmiri-seed=42 -Zmiri-num-cpus=4`, `-Zmiri-disable-isolation` for host I/O/clocks, `#[cfg(miri)]` stubs for FFI/`asm!`) |

Map every report frame (`fast_unwind_on_malloc=0` if truncated in allocator), put owner+date-annotated third-party suppressions in `asan.supp` without deleting checks, wire requested CMake `option(SANITIZE ...)` or pinned-nightly CI lanes, and in `build/run` mode rerun the exact failing command after repair until clean. Return toolchain/target pins, parsed defect class + `file:line`, and requested build/CI/suppression artifacts.
