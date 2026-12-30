---
name: nodejs-internals-diagnosis
description: 'Use when Node.js segfaults, addon crashes, leaks, event-loop anomalies, thread-pool saturation, V8 deoptimizations, or binding.gyp failures need diagnosis. Not for code edits or service restarts.'
disable-model-invocation: true
---

# Node.js internals diagnosis

Diagnose Node.js native segfaults/addon crashes, native memory leaks, V8 heap leaks, event-loop handle leaks, libuv thread-pool saturation, V8 deoptimization storms, or `binding.gyp` ABI/build failures to one tool-evidenced root cause without editing source or restarting services (write only local diagnostic artifacts + report; delete to roll back).

## Seven-class evidence capture and root-cause tree

Require Node.js version, OS/arch, and one supported symptom class (else `blocked: unsupported-failure-class`):
1. `Segfault / addon crash`: capture GDB/core `thread apply all bt full`, fault address, and DSO; audit N-API/V8 `HandleScope`/`Persistent` and `libuv` close lifetimes (`C++ object lifetime violation`).
2. `Native memory leak`: run ASan/Valgrind leak trace to earliest addon allocation frame vs missing free/`Persistent` buffer pin (`native allocation leak`).
3. `V8 heap leak`: diff two `--heapsnapshot-signal=SIGUSR2` / `v8.writeHeapSnapshot()` snapshots to pinpoint growing closure, listener, unbounded cache, or `setInterval` retainers (`V8 retaining-path leak`).
4. `Event-loop anomaly`: inspect `process.getActiveResourcesInfo()` / `uv_print_active_handles()` for unclosed, re-registered, or mis-ref'd timers/sockets/pipes/`uv_poll_t` (`libuv handle leak` / `event-loop handle leak`).
5. `Thread-pool saturation`: measure `UV_THREADPOOL_SIZE` (default `4`) queue depth and wait times against blocking crypto/fs/DNS/addon calls (`thread-pool starvation`).
6. `V8 deoptimization`: parse `--trace-deopt` for inconsistent property insertion orders or divergent constructor shapes (`megamorphic IC` / `hidden-class layout mismatch`).
7. `binding.gyp failure`: verify `binding.gyp`, `build/`, and `build/config.gypi` include/lib flags, OS conditionals, and `abi_{NODE_MODULE_VERSION}` parity (`ABI mismatch`).

Halt `blocked: missing-evidence` on empty/errored tool runs or `blocked: ambiguous-root-cause` on contradictory signals (e.g., flat heap snapshot under reported leak), and return failure class, root cause, tool evidence, and any missing-evidence gaps.
