---
name: tests-adversarial
description: 'Use when hardening error handling, boundary rejection, concurrency/subprocess containment, and sanitizer cleanliness by attacking silent failures at public seams. Not for TDD feature slices (use tests-practices) or test deletion (use tests-purge-unneeded).'
---

# Adversarial test authoring

Attack inputs, ordering, timing, state transitions, resource exhaustion, and impossible states through public APIs so every failure path fails fast and loudly with a typed/descriptive error and zero sanitizer warnings. Local VCS-recoverable writes only.

## Procedure

1. Inventory unguarded assumptions from actual source across six surfaces: inputs (`0`, `-1`, `MAX_INT`, `NaN`/`Inf`/`-0.0`, NUL/Unicode edges, empty/full collections, corrupt frames), ordering/concurrency, timeouts/clock skew, half-initialized/double-close state, resource exhaustion (FDs, `ENOSPC`, pool saturation), and re-entrancy/cycles. Test limits at `N-1`, `N`, `N+1`.
2. Write one public-seam violation test per assumption witnessing actual entry into the protected path and asserting the specific guard error (shared generic errors, empty selections, or bare timeouts prove nothing; start checker tests from valid fixtures + one planted defect; use causal synchronization for concurrency).
3. Subprocess & blocked-write containment: in Go `TestMain`, dispatch helper modes before `m.Run()` to prevent test-binary fork bombs. Launch children only via an out-of-scope supervisor into a dedicated OS scope (cgroup v2 subtree checking both `cgroup.procs` and `cgroup.events` `populated=0`, or dedicated `SID`/`PGID`) with isolated `TMPDIR`, hard task cap, and wall deadline; terminate only verified matching `(scope, PID, start_time, exe, cmdline)` members (never `pkill -f` or `pgrep -c`, `man7.org/linux/man-pages/man1/pgrep.1.html` checked 2026-12-18) and fail if scope emptiness is unproven. Prove blocked writes with a single-reader `io.Pipe`/`net.Pipe` 1-byte `io.ReadFull` multi-byte entry witness + non-return (plus OS syscall wait-state on the exact pipe fd for native subprocesses).
4. Fix exposed silent failures offensively: reject hostile external input with typed boundary errors, and repair broken interior assumptions with stronger types/parsers plus fail-fast assertions rather than silent fallback defaults.
5. Run the full suite under <=2 matching sanitizers (`ASan`/`MSan`, `TSan`/`-race`, `Miri`; record toolchain sanitizer gaps explicitly) and commit only on exit `0` (`1` untested assumptions, `2` silent failures, `3` crashes/sanitizer faults).
