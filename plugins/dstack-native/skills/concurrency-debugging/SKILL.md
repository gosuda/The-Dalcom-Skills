---
name: concurrency-debugging
description: 'Use when reading TSan race reports, debugging deadlocks with GDB thread inspection, analyzing Helgrind lock-order violations, or reviewing std::atomic and happens-before usage. Not for choosing memory orderings or writing lock-free code: use memory-model. Not for other sanitizers or sanitizer CI setup: use sanitizers.'
---

# Concurrency debugging

Diagnose data races (unsynchronized conflicting accesses to one address without a happens-before edge) and deadlocks (thread-mutex wait cycles) from TSan, Helgrind, GDB, or concurrent C/C++/Rust source. Read-only chat report emitting root-cause access pairs/cycles, concrete fixes, and verification commands.

## Sanitizer, lock-order, and live-attach workflows

1. `ThreadSanitizer` (C/C++: `gcc/clang -fsanitize=thread -g -O1 -o prog main.c`, `TSAN_OPTIONS="halt_on_error=1:second_deadlock_stack=1" ./prog`; Rust nightly + `rust-src` on supported hosts `aarch64/x86_64-apple-darwin`, `aarch64/x86_64-unknown-linux-gnu`, `x86_64-unknown-freebsd` checked 2026-12-22: `RUSTFLAGS="-Zsanitizer=thread" cargo +nightly test -Zbuild-std --target "$(rustc +nightly --print host-tuple)"`): extract both conflicting stacks, threads, and address. Fix shared state with mutex/`Arc<Mutex<T>>` or atomics (`memory_order_relaxed` even for benign counters), broken DCL with `std::call_once`, compound updates with `fetch_add`/CAS, iteration races by holding the lock across the loop, and `shared_ptr` pointees with pointee synchronization.
2. `Helgrind` (`valgrind --tool=helgrind --log-file=helgrind.log ./prog`): enforce one global mutex acquisition order `M1 -> M2` across all call sites (filtering expected custom spinlock/lock-free noise).
3. `GDB live deadlock` (`gdb -p $(pgrep prog)` -> `info threads`, per-thread `bt` / Python `gdb.selected_inferior().threads()` dump, and glibc `((pthread_mutex_t*)addr)->__data.__owner` when on glibc): extract the exact thread-to-mutex cycle.
4. `Happens-before & atomics`: collapse check-then-store TOCTOU into `compare_exchange_strong`, and justify every cross-thread non-atomic read with an explicit edge (`store(release)` -> `load(acquire)`, thread create -> start, thread exit -> `join`, `unlock(M)` -> `lock(M)`).

Return the conflicting access pair or lock cycle, fix per site, and clean TSan/Helgrind/GDB verification command.
