---
name: runtime-forensics
description: 'Use when a live or reproducible process misbehaves or hits a non-crashing syscall or library-call failure and the cause must be found from debugger, profiler, dump, logs, process state, or strace/ltrace call tracing. Not for repairing the fault once found: use grill-core.'
---

# Runtime forensics

Diagnose why a running or reproducible local process misbehaves using the smallest non-destructive observation tool, prove the mechanism with one reversible probe, and map it to `file:symbol:line` without editing product source or restarting services. Store scratch captures in a temp dir (delete on rollback), and obtain explicit human approval before attaching (`-p`) to shared/unowned processes (noting brief attach pause), signaling/killing processes, or touching remotes.

## 1. Five-step interval capture and reversible probe

1. Bind symptom class, target (binary/version, PID/core, args, env, workload), and failing interval (+ passing control), selecting the minimal tool: CPU profiler (spin/CPU), heap recorder (leak/growth), debugger core/bt (crash), thread dump + lock owners (hang), filtered syscall/call tracer (`references/strace-patterns.md` for local `strace`/`ltrace`, writing `-o` to temp dir unless cwd requested), or sanitizer rebuild (corruption/race).
2. Capture identical-workload signal over the failing interval with exact command/env logged.
3. Reduce to one responsible operation inside the interval (hot self-time frame, heap retainer root, lock cycle, or first failing syscall + `errno`).
4. Confirm causality with one reversible probe (conditional breakpoint count, watchpoint, dynamic tracepoint counter, or input-ablated capture), remove all probes immediately, and pivot or halt `blocked` if refuted.
5. Map to `file:symbol:line` via debug info and report signal, artifact lines, probe result, location, gaps, and repair owner.

## 2. Installed-binary verification and `ENOSPC`/inode diagnosis

- Replaced Linux executable check (read-only): verify `type -P NAME` (privately checking `type -a` wrappers without leaking env/argv/aliases), `sha256sum --check` against an independent build digest, and `stat -Lc '%d:%i'` vs `/proc/<pid>/exe` (including ` (deleted)` mappings, hashing distinct running images without killing processes).
- `ENOSPC` / temp-file failures: run bounded `df -h` and `df -i` separately on nearest existing parent mounts (checking `IFree == 0` on tmpfs). Redirect per-worker `TMPDIR`, `GOCACHE`, and both `CARGO_TARGET_DIR` + `CARGO_BUILD_BUILD_DIR` to a mount with spare bytes and inodes and verify one real operation before reclaiming anything. Rank inode hogs via `find "$dir" -xdev -printf . | wc -c` (inspecting `rip -s` graveyards without wildcards) and remove only verified idle job-owned regenerable dirs (`rm -rf -- "$dir"`), requiring separate authorization for permanent deletion.
