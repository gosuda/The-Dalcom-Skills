---
name: tui-testing
description: 'Use when testing a terminal UI over a PTY with pinned TERM, color, locale and size, parsed screen cells, raw ANSI negotiation bytes, application-state checks and process cleanup. Not for browser or Electron pages: use browser-testing. Not for native desktop windows: use gui-testing. Not for cross-service journeys: use e2e.'
---

# TUI testing

Run repeatable pseudo-terminal (PTY) UI tests in the parent session (zero subagents), parsing raw byte streams through a stateful VT emulator (`pyte` or equivalent) to assert cell/cursor/attribute state AND external persisted/served application state. Route browser/Electron to `browser-testing`, native desktop windows to `gui-testing`, one-off plain CLI runs to `tests-advanced` (`control-cli`), and multi-service journeys to `e2e`. Report unavailable capabilities or sandboxes `not run`.

## PTY profile, sandbox, and VT protocol verification

- Run untrusted/unpinned code strictly in a credential-free, network-denied sandbox with a private PTY (else static-only `not run`). Allowlist env vars with disposable `HOME`/config/data/session dirs; build, copy, and SHA-256 hash a private executable snapshot before launch.
- Pin `TERM` (valid deployed `terminfo(5)` entry, ncurses 6.6 https://invisible-island.net/ncurses/man/terminfo.5.html), `COLORTERM`/depth, `LANG`/`LC_ALL`, and identical PTY (`TIOCSWINSZ`) + VT-emulator `(rows, cols)`.
- Create the controlling PTY under a monotonic deadline + `finally` block via `pty.fork()` or `openpty()` + child `os.login_tty(slave)` without `setsid()` or double-closing descriptors (`pty` https://docs.python.org/3/library/pty.html; `openpty(3)` https://man7.org/linux/man-pages/man3/openpty.3.html); once screen/state readiness holds (zero fixed sleeps), verify `tcgetpgrp(master) == os.getpgid(child_pid)` (else `not run`).
- Concurrently drain master bytes with bounded reads, incremental UTF-8 decode, and stateful VT emulation (never asserting raw-stream substrings alone). Buffer split sequences and answer claimed terminal queries once (`ctlseqs` XTerm #413 https://invisible-island.net/xterm/ctlseqs/ctlseqs.html): DA1 (`CSI c` -> `CSI ? ... c`), DA2 (`CSI > Ps c`), `XTGETTCAP` (`DCS + q Pt ST` -> `DCS 1/0 + r ... ST` for keys/`Co`/`TN`/`RGB`), and `OSC 10/11 ; ? ST` dynamic color queries.
- Send inputs one-by-one with logged hex offsets + post-read condition rechecks (`0d` Enter, bare `1b` Esc, `03` Ctrl-C, bracketed paste `ESC[200~...ESC[201~`). Cover keyboard focus/caret, post-startup `TIOCSWINSZ` + `SIGWINCH` resize (resizing VT emulator before parsing redraws), mode `1049`/`1047`/`1048` alt-screen restore on quit, mouse modes (`1000`/`1002`/`1005`/`1006` SGR `CSI <`/`1016`), wide/combining graphemes (UAX #11 https://www.unicode.org/reports/tr11/ and UAX #29 https://www.unicode.org/reports/tr29/ Unicode 18.0.0), and `NO_COLOR` + `TERM=dumb` runs. Normalize narrow per-run timestamps/PIDs/temp paths and prove 2-run determinism plus external file/DB/IPC/server state.

## Graceful exit proof and `finally` cleanup (inspected 2026-12-18)

Poll target `waitpid(pid, WNOHANG)` (`waitpid(2)` https://man7.org/linux/man-pages/man2/waitpid.2.html) while draining until reaped and `EIO`/EOF arrives (requiring normal quit, drained output, normal exit status without double-reap, and independent state check for graceful exit). In `finally`, bound-terminate/escalate and reap owned child/process-group survivors, close all PTY fds, delete disposable dirs, and report profile, hex inputs, parsed frames, query/reply bytes, external state proof, wait status, verdict, and separate cleanup status.
