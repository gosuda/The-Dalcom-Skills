# Concurrency design

Shared concurrency principles for `optimize-extremely`, `optimize`, and `fastopt` (governing benchmark protocol, behavior contract, and win threshold stay in the caller; language-specific APIs live in `practice-{rust,cpp,c,zig}` `concurrency.md`, and atomic ordering proofs route to `memory-model`). Admit concurrency only on a measured hot path while preserving output determinism, error/cancellation semantics, Go `-race` / ThreadSanitizer cleanliness, and stress/deterministic concurrency tests (`not run` race detector blocks verification).

## Core techniques

- `Sharding`: partition hot contended locks/counters by key/hash/range/worker with shard count sized from measured contention, core count, and key skew. Reduce per-shard counters at close or enforce one global lock order across multi-shard ops; preserve deterministic merge order.
- `Bounded queues vs lock-free`: default to bounded queues/channels with explicit full policies (`block`, `reject`, `drop/overwrite`) and short mutex critical sections (never holding locks across I/O, slow compute, or thread-hopping `.await`; drain/close deterministically on shutdown). Introduce lock-free structures only after measured lock contention, proving ABA safety, concurrent reclamation, progress, and `memory-model` happens-before edges.
- `False sharing`: isolate hot cross-thread written counters/slots onto distinct cache lines (`#[repr(align(64))]` / `alignas(64)` on 64-B x86-64 lines, or thread-local accumulators), paying padding bloat only when hardware coherency counters justify it.
- `Structured concurrency`: scope all spawned tasks under an owner that bounds concurrency (pool/semaphore), cancels/drains children on first error or timeout without swallowing failures or leaking handles/PTYs/locks, offloads blocking calls to blocking pools, and reassembles results deterministically.

Sources checked 2026-12-18: Rust `std::sync` (<https://doc.rust-lang.org/std/sync/>), Tokio (<https://tokio.rs/tokio/tutorial/shared-state>), C++ `<thread>` (<https://en.cppreference.com/w/cpp/thread>), C `<threads.h>` (<https://en.cppreference.com/w/c/thread>), Zig `std.Io` (<https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/Io.zig>), ThreadSanitizer (<https://clang.llvm.org/docs/ThreadSanitizer.html>).
