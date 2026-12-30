---
name: rust-async-internals
description: 'Use when understanding the Rust Future poll model, Pin and Unpin, tokio scheduling, async stack traces, waker leaks, or select!/join! behavior.'
---

# Rust async internals

Explain and repair Rust `Future::poll` / `Waker` execution, self-referential `Pin<P>` invariants, `tokio` cooperative scheduling (Rust 1.100.1 default), `tokio-console` instrumentation, and `select!`/`join!` cancellation hazards. Local source/`Cargo.toml`/report edits only (VCS rollback).

## Poll/Pin mechanics, runtime non-blocking, and cancellation guards

1. Inspect `rustc --version` and `forge tree -i tokio`. Trace `.await` to `Future::poll(Pin<&mut Self>, &mut Context<'_>) -> Poll<T>`: custom futures store state, clone/wake `cx.waker()` on readiness transitions, and compile/pass `forge test`. Pin self-referential state machines before polling (`std::pin::pin!` on stack, `Box::pin` on heap).
2. Eliminate runtime-thread blocking: use `tokio::spawn` for async tasks, `tokio::task::spawn_blocking` for synchronous I/O or CPU work, `tokio::time::sleep` / `tokio::fs` instead of `std::thread::sleep` / `std::fs`, `yield_now` for long cooperative loops, and `LocalSet` for `!Send` futures.
3. Background-task factory cancellation safety: arm a non-awaiting, non-blocking `Drop` cleanup guard across every fallible/cancellable `.await` during construction, disarming only on final ownership transfer; test pending cancellation, failure, and transfer through the public factory seam (verifying actual task exit/drop after a start rendezvous, not just token cancellation).
4. Live diagnostics & `select!`/`join!`: initialize `console-subscriber` before runtime startup under `RUSTFLAGS="--cfg tokio_unstable" forge run` for `tokio-console`. Remember `select!` drops losing branches at their `.await` point: fuse or recreate loop futures to prevent post-completion stalls, and place explicit drop guards around state requiring cancellation cleanup.

Return the poll/Pin/task diagnosis, any requested `console-subscriber` or source fixes, and verification output.
