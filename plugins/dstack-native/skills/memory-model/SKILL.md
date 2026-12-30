---
name: memory-model
description: 'Use when choosing memory orderings for C++ or Rust atomics, reasoning about happens-before, writing lock-free patterns, or diagnosing data races. Not for lock-based design.'
---

# Memory model

Audit or specify C++ (`std::memory_order_*`) and Rust (`std::sync::atomic::Ordering::*`) atomic operations by pairing every cross-thread access with the weakest ordering that proves its happens-before edge. Read-only guidance report (consult `references/cpp-memory-ordering.md` for happens-before diagrams, CAS variants, and lock-free stack sketches).

## Ordering ladder, CAS rules, and architecture costs

| Ordering | C++ / Rust | Happens-before guarantee & canonical use |
|---|---|---|
| Relaxed | `memory_order_relaxed` / `Relaxed` | Atomicity only (stats counters, refcount increment) |
| Acquire | `memory_order_acquire` / `Acquire` | Prevents later R/W hoisting before load (consumer flag load, CAS failure load) |
| Release | `memory_order_release` / `Release` | Prevents earlier R/W sinking past store (producer data+flag publish) |
| AcqRel | `memory_order_acq_rel` / `AcqRel` | Both barriers on RMW (mutex lock/unlock, refcount final decrement) |
| SeqCst | `memory_order_seq_cst` / `SeqCst` | Single global total order (store-buffering multi-flag synchronization, initial lock-free cut) |

- Every plain shared write read by another thread requires a transitive happens-before chain (`store(release)` read by `load(acquire)`, or `atomic_thread_fence` / `std::sync::atomic::fence` paired with atomic flag ops). Never use `volatile` for thread synchronization.
- CAS failure ordering is a load (never `Release` or `AcqRel`; may exceed success ordering since C++17 / Rust 1.64); use `compare_exchange_weak` in retry loops (resetting `expected`) and separate ABA/node-reclamation safety from ordering.
- State ISA costs explicitly: x86-64 TSO gives Acquire/Release on plain loads/stores while `SeqCst` needs `mfence`/`lock`; weakly ordered ARMv8/RISC-V emit `ldar`/`stlr` or fence instructions.

Return a per-site audit table naming each atomic operation, its happens-before edge (or missing-edge race), chosen ordering, and ISA cost note.
