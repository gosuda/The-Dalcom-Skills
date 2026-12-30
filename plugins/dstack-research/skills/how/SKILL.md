---
name: how
description: 'Use when the user asks "how does X work" and wants an architecture walkthrough of the code path or subsystem, including its gotchas, or asks why code, a design choice, a data-backed threshold, or a regression works a certain way and wants cited decisions and tradeoffs from commits, pull requests, issues, and design records. Don''t use for tasks that require source or remote-system changes.'
---

# How

Explain how a named symbol, path, config key, or subsystem works today (`present behavior` trace), why it was built that way (`historical decision` record), or both in separate sections when asked both—never inferring past intent from present code. Strictly read-only chat output (ask to disambiguate if a name matches multiple targets; return `no-evidence` naming searched paths if absent, or `inconclusive` behind binaries/shallow clones/empty squashes/opaque services).

## Present-path trace vs chronological decision trail

- `Present behavior`: locate the entry point structurally without opening unrelated files, trace execution order, control conditions, and data transforms with `file:line-range` citations, highlight architectural seams (external libs, syscalls, IPC/network, I/O) with latency/failure/coupling costs, and surface non-signature gotchas (implicit invariants, silent edge cases, global state, divergent error paths, hidden perf cliffs).
- `Historical record`: trace introducing + modifying commits (`git log -S/-G/-L/--follow`, `git blame`, merges) and read full commit messages, ADRs/RFCs/changelogs, and referenced PRs/issues (`gh`/`glab` read-only when network is available; ask explicit approval before any `git fetch`/unshallow). Separate findings strictly into `Cited record` (SHA/PR/issue/doc + stated tradeoffs), explicitly labeled `Inferences` (from diff/timing), and `Unanswered by record` gaps.

Close with `done`, `no-evidence`, or `inconclusive`.
