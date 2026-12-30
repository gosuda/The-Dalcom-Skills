---
name: rust-debugging
description: 'Use when debugging Rust binaries with GDB or LLDB, enabling pretty-printers, interpreting panics and backtraces, debugging async with tokio-console, or stepping through no_std code. Not for explaining the poll model, Pin, or select!/join! behavior: use rust-async-internals.'
---

# Rust debugging

Localize Rust panics, wrong values, hangs, stuck `tokio` tasks, and bare-metal faults using debug builds, `rust-gdb` / `rust-lldb`, `RUST_BACKTRACE`, temporary `tracing`, `tokio-console`, or `probe-rs` / OpenOCD. Local temporary instrumentation and debugger runs only (remove temporary instrumentation or list edits for VCS rollback; consult `references/rust-gdb-pretty-printers.md` for manual sysroot `gdb_lookup.py` / `lldb_lookup.py` loading).

## Debug workflow

1. Build with symbols (`forge build`, or `[profile.release-with-debug]` / split ELF debug via `objcopy --only-keep-debug` + `strip --strip-debug` + `objcopy --add-gnu-debuglink`) and launch `rust-gdb <bin>` or `rust-lldb <bin>` so `String`/`Vec`/`Option` pretty-printers load.
2. Break and inspect: `break myapp::module::fn` or `break rust_panic` (`b` in LLDB), `run`/`next`/`step`/`continue`, and read `p val`, `info locals` / `frame variable`, and `bt` / `thread backtrace`.
3. Panics, tracing & async: capture `RUST_BACKTRACE=1` or `full` (or `Backtrace::force_capture()`, noting `panic = "abort"` drops unwinds) and fix the violated invariant/bounds/overflow at its root; add temporary `#[tracing::instrument]` spans or `console-subscriber` (`tokio/tracing` + `RUSTFLAGS="--cfg tokio_unstable"` -> `tokio-console`) when execution flow or poll stalls need live visibility; use `probe-rs run --chip <chip>` or OpenOCD + `rust-gdb` on embedded targets.

Return the pinpointed root cause, reproducing debugger/backtrace transcript and commands, and any local edits to revert.
