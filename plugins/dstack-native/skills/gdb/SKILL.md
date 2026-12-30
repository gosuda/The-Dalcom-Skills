---
name: gdb
description: 'Use when running GDB: breakpoints, watchpoints, segfault or hang debugging, reverse debugging, remote gdbserver, core dumps, pretty-printers, Python scripting, or per-thread backtraces. Not for deadlock cycles or race reports: use concurrency-debugging.'
---

# GDB

Localize crashes, hangs, wrong values, and state bugs in C/C++ binaries, core dumps, live PIDs, or `gdbserver` targets with GDB. Read-only chat output emitting exact commands and frame/register/memory diagnosis (route multi-mutex deadlock cycles and TSan/Helgrind races to `concurrency-debugging`; consult `references/cheatsheet.md` and `references/scripting.md` for extra shortcuts and Python pretty-printers).

## Symbols, session startup, stops, and state inspection

- Build with `-g -Og` (or release `-g -O2` + split symbols: `objcopy --only-keep-debug prog prog.debug && strip prog && objcopy --add-gnu-debuglink=prog.debug prog`). Recommended `~/.gdbinit`: `set history save on`, `set print pretty on`, `set print array on`, `set pagination off`.
- Launch: `gdb ./prog`, `gdb ./prog core`, `gdb -p <pid>`, `gdb --args ./prog ...`, CI `gdb -batch -ex 'run' -ex 'bt' ./prog`, or remote `gdbserver :1234 ./prog` + host `target remote <ip>:1234` (using cross `aarch64-linux-gnu-gdb` for foreign arches).
- Break/watch/step: `break file.c:42`, `break *0x400abc`, `break foo if x > 10`, `tbreak`, `rbreak ^mylib_.*`, `catch throw`, `catch syscall mmap`, `watch x` / `rwatch` / `awatch`, `commands N ... end`, `next`/`step`/`nexti`/`stepi`/`finish`/`until N`.
- Inspect: `bt full`, `frame N`, `info locals`, `info args`, `info registers rip rsp rbp`, `print/x *ptr`, `print arr[0]@10`, `x/10wx addr`, `x/s addr`, `x/i $rip`; threads via `info threads`, `thread apply all bt full`, `set scheduler-locking on`.

## Reverse debugging and hardware branch trace

- Software reverse execution (on a live stopped process): `break main; run; record; continue` -> `reverse-continue` / `reverse-step` / `reverse-next` -> `record stop` only when finished.
- Hardware branch trace (Intel PT/BTS): `break main; run; record btrace`, set a pre-exit breakpoint/catchpoint (`catch syscall exit exit_group` on Linux) so the inferior stays alive, `continue`, then read `record instruction-history`.

Return the localized fault (frame, variable, register, or instruction) with reproducing commands, or name the exact blocker (`No symbol table`, corrupt stack `??`, missing core/target) and remedy.
