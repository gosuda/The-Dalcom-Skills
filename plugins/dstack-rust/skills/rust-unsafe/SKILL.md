---
name: rust-unsafe
description: 'Use when writing, reviewing, or auditing unsafe Rust, or understanding raw pointers, transmute, UnsafeCell, and safe abstractions over unsafe code.'
---

# Rust unsafe

Audit `unsafe` Rust blocks, `unsafe fn`/`trait` contracts, `Send`/`Sync` impls, transmutes, `UnsafeCell`, and native/JIT bridges read-only, mapping every operation across the five `unsafe` capabilities (`*const/*mut` deref, `unsafe fn`/`extern "C"` calls, `static mut`, `unsafe impl`, `union` field reads) against `references/unsafe-patterns.md` (writing a file only if explicitly requested at a new unused path outside the reviewed tree). Keep `/// # Safety` source comments intact while stripping external author rationale.

## Cold review, five-capability audit, and safe-consumer reproducers

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

1. Verify every pointer deref proves non-null, alignment, initialization, lifetime validity, non-overlapping `&mut` aliasing (`UnsafeCell` for interior mutability), and `checked_add`/`checked_mul` pointer math.
2. Verify every `unsafe fn` states concrete caller preconditions in `/// # Safety` (splitting oversized `unsafe` blocks per invariant), zero-sized `Layout`s bypass `alloc`/`dealloc`, manual `Send`/`Sync` impls prove thread safety, `transmute` preserves size + bit validity (preferring `TryFrom`/`from_bits`/`from_ne_bytes`), and FFI/NAPI bridges contain panics (`catch_unwind` after pointer checks, `JsDeferred` `Drop` safety, `Drop` thread-local restore) and match JIT/CLIF `param_types` 1:1.
3. Plan Miri (`cargo +nightly miri test -p <crate> --lib` with `MIRIFLAGS="-Zmiri-strict-provenance -Zmiri-symbolic-alignment-check"` plus tree-borrows, noting host-JIT/`mmap(PROT_EXEC)` limits and distinct fn-pointer cast addresses) and prove broken safe-API invariants defensively via a standalone `#![forbid(unsafe_code)]` scratch crate under `$TMPDIR` with zero live-target exploits.

Return per-block invariant/checklist findings, safe-consumer reproducer/Miri plan, `references/unsafe-patterns.md` pointers, and two-axis isolation (or `not run`).
