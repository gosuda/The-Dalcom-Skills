# DStack Native

DStack workflows for native systems, toolchains, and performance.

17 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-native@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-native@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-native@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-native --yes

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-native@dstack
```

Hermes Agent cannot install `dstack-native` as a whole plugin (`hermes-agent` `6337f1f2`, verified 2026-10-30): its install-time scanner marks security teaching examples as dangerous and `--force` does not override the verdict. Use another supported surface above or `gh skill install` below instead.

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-native/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-native:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| abi-and-calling-conventions | Use when explaining System V AMD64, ARM AAPCS, RISC-V psABI, stack frames, variadic calls, or FFI register rules. |
| assembly-arm | Use when reading or writing AArch64 or AArch32 Thumb assembly, inline asm in C, AAPCS64 register roles, or NEON and SVE vector code. |
| assembly-x86 | Use when reading GCC or Clang x86-64 assembly, writing inline asm, decoding AT&T syntax, or applying System V AMD64 register rules. |
| c-hardening-baseline | Use when C code is written or audited and needs a pure-C baseline: standard, undefined behavior, integer and buffer safety, sanitizers, fuzzing, build flags. |
| code-generation-and-backends | Use when reading llc output, tracing IR through legalization and instruction selection, or scoping a new LLVM target. |
| compiler-frontend | Use when building a lexer, Pratt or recursive-descent parser, AST, symbol table, type checker, or LLVM IR emitter for a language or DSL. |
| concurrency-debugging | Use when reading TSan race reports, debugging deadlocks with GDB thread inspection, analyzing Helgrind lock-order violations, or reviewing std::atomic and happens-before usage. |
| dynamic-linking | Use when debugging shared library load failures, setting RPATH or RUNPATH, applying soname versioning, writing dlopen plugins, or intercepting with LD_PRELOAD. |
| elf-inspection | Use when examining ELF binaries with readelf, objdump, nm, or ldd: dependencies, symbols, sections, relocations, build IDs, or hardening, or when enabling RELRO, PIE, stack canaries, FORTIFY_SOURCE, CET, CFI, or seccomp filters, or checking a binary with checksec. |
| gdb | Use when running GDB: breakpoints, watchpoints, segfault or hang debugging, reverse debugging, remote gdbserver, core dumps, pretty-printers, Python scripting, or per-thread backtraces. |
| kernel-internals | Use when diagnosing scheduler latency, kmalloc vs vmalloc, page cache, meminfo under pressure, or OOM victim choice, or when reading kernel/sched, mm, or fs source. |
| make | Use when writing or debugging Makefiles, understanding pattern rules and automatic dependency generation, managing CFLAGS/LDFLAGS, or diagnosing incremental build, phony targets, or recursive make. |
| memory-model | Use when choosing memory orderings for C++ or Rust atomics, reasoning about happens-before, writing lock-free patterns, or diagnosing data races. |
| reverse-engineering | Use when triaging an unknown binary, decompiling with Ghidra, scripting radare2, or diffing two builds for patched functions. |
| runtime-forensics | Use when a live or reproducible process misbehaves or hits a non-crashing syscall or library-call failure and the cause must be found from debugger, profiler, dump, logs, process state, or strace/ltrace call tracing. |
| sanitizers | Use when building, running, or interpreting ASan, UBSan, TSan, MSan, LSan, HWASan, or Miri for native or Rust code, including memory-corruption debugging, unsafe-code validation, and sanitizer CI wiring. |
| zig-cross | Use when building Zig or C for another platform with Zig: target triples, -mcpu features, zig cc cross-compiles, multi-target build.zig, bare-metal Cortex-M, or WebAssembly. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
