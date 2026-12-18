# DStack Native

DStack workflows for native systems, toolchains, and performance. Install it with `claude plugin install dstack-native@dstack` in Claude Code or `codex plugin add dstack-native@dstack` in Codex; Claude Code invokes its skills as `/dstack-native:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- Debugging: `/skill:gdb`, `/skill:sanitizers`, `/skill:concurrency-debugging`, `/skill:memory-model`, `/skill:kernel-internals`.
- Finding why a live or reproducible process misbehaves from debugger, profiler, dump, logs, or process state, and local call-level syscall/library-call tracing (`strace`/`ltrace` via `references/strace-patterns.md`, trace-only, explicit attach permission, working-directory output only when requested): `/skill:runtime-forensics`.
- Binaries and linking: `/skill:elf-inspection`, `/skill:dynamic-linking`, `/skill:abi-and-calling-conventions`, `/skill:assembly-x86`, `/skill:assembly-arm`. Building: `/skill:make`, `/skill:zig-cross` (verifies target triples and build outputs before hand-back). Compilers: `/skill:compiler-frontend`, `/skill:code-generation-and-backends`.
- Hardening and languages: `/skill:c-hardening-baseline` (user only), dstack-code `/skill:practice-go`. Unknown binaries: `/skill:reverse-engineering`.
