---
name: elf-inspection
description: 'Use when examining ELF binaries with readelf, objdump, nm, or ldd: dependencies, symbols, sections, relocations, build IDs, or hardening, or when enabling RELRO, PIE, stack canaries, FORTIFY_SOURCE, CET, CFI, or seccomp filters, or checking a binary with checksec. Not for modifying binaries. Not for runtime sanitizer builds: use sanitizers.'
---

# ELF inspection

Inspect ELF binaries and shared libraries read-only (`default` mode) or recommend toolchain-verified binary-hardening flags and seccomp allowlists (`binary-hardening` mode; grounded against GCC 16.x, Clang 23.1.4, binutils 2.47, glibc 2.44). Mutate zero files; never run `ldd` on untrusted binaries (use `readelf -d` instead, as `ldd` invokes the dynamic loader; route runtime sanitizer builds to `sanitizers`, and consult `references/cheatsheet.md` for flag/section tables).

## 1. Static ELF triage, symbols, size, and build identity

- Format & build ID: `file prog`, `size --format=sysv prog`, `readelf -n prog | grep 'Build ID'` (compare Build IDs first before diffing builds).
- Dependencies & headers: `readelf -h/-S/-l/-d/-s/-r/-n/--debug-dump=info prog` (use `-l` program headers when section headers are stripped); `ldd -v ./prog` on trusted binaries only.
- Symbols & disassembly: `nm -D ./libfoo.so`, `nm -C -u prog`, `nm -S --defined-only prog | sort -k2 -nr | head -20` (plus `-Wl,--print-map` or `bloaty` for size ranking); `objdump -d -M intel -S prog`, `objdump -s -j .rodata prog`.

## 2. Measuring and recommending binary hardening

Audit current mitigations first (`checksec --file=prog`, `readelf -h` `ET_DYN` PIE, `readelf -l/-d` `GNU_RELRO` + `BIND_NOW` Full RELRO, `GNU_STACK` `RW` NX, `nm`/`readelf -s` `__stack_chk_fail` canary, `objdump -d` `__*_chk` FORTIFY count):
- Baseline C/C++ flags (gate on compiler/glibc; drop and log rejected flags): `-O2 -pipe -fstack-protector-strong -fstack-clash-protection -fcf-protection=full -D_FORTIFY_SOURCE=3 -D_GLIBCXX_ASSERTIONS -fPIE -Wformat -Wformat-security -Werror=format-security` (`-fPIC -shared` for `.so`; fallback `_FORTIFY_SOURCE=2` pre-GCC 12/Clang 9/glibc 2.34) + `-pie -Wl,-z,relro,-z,now,-z,noexecstack,-z,separate-code` (optional `-Wl,-z,nodlopen,-z,nodump,--as-needed`).
- Advanced & arch-specific: Clang LTO CFI (`-fsanitize=cfi -fvisibility=hidden -flto`, plus `-fsanitize-cfi-cross-dso` across full-LTO DSOs); x86-64 CET (`readelf -n` `IBT`/`SHSTK`, runtime shadow stack requires CET CPU `user_shstk`, Linux >=6.6 `CONFIG_X86_USER_SHADOW_STACK=y`, glibc >=2.39, tunable opt-in); AArch64 `-mbranch-protection=standard` (`BTI`/`PAC` notes) and ARMv8.5+ `-fsanitize=memtag-stack -march=armv8a+memtag`; post-init `libseccomp` `SCMP_ACT_KILL_PROCESS` allowlists derived from `strace -c` and verified SIGSYS-free under `strace`.

Return quoted commands, relevant output lines, and conclusions (or the version-pinned `checksec` + hardening/seccomp report).
