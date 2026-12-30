---
name: reverse-engineering
description: 'Use when triaging an unknown binary, decompiling with Ghidra, scripting radare2, or diffing two builds for patched functions. Not for ELF structure basics: use elf-inspection.'
---

# Reverse engineering

Analyze unknown binaries, stripped executables, C++ vtables, firmware images, or build-to-build binary diffs strictly on copies inside a named scratch directory (and inside an isolated credential-free VM/lab for untrusted binaries; zero in-place edits on originals, zero target execution in clean-room/frozen-corpus work, and zero network/endpoint contact). Confirmed against Ghidra `>=12.2` / PyGhidra `3.2.0` and radare2 `6.2.0`.

## 1. Triage, headless/scripted decompilation, and binary diffing

1. Triage copy first: `file`, `strings -n 8` / `strings -el`, `xxd`, `readelf -h/-s`, `nm -D`, `checksec --file=<copy>`. Unpack (`upx -d`) or extract firmware (`binwalk -e`) before disassembling, matching exact ARM vs Thumb / ISA mode.
2. Ghidra (`>=12.2` for GHSA-pjx5-3v6w-px6v; JDK 25 + PyGhidra 3.2.0 via `support/pyghidraRun` or headless `analyzeHeadless <proj_dir> <Proj> -import/-process <bin> -scriptPath <dir> -postScript <Script>`, or `pyghidra.start()`; never terminate a running analyst GUI to attach in-process PyGhidra, and never start unauthenticated RCE-exposed `ghidra-bridge` TCP 48884): recover types/signatures, resolve C++ `_Z` names (`c++filt`) and vtable slots, locate stripped `main` via `__libc_start_main` / entry args + GOT/string/syscall xrefs + unwind FDE boundaries (translating ELF load addresses from actual tool memory maps).
3. radare2 (`r2 -qc 'aaa; afl; s main; pdf; iz' <copy>`; `r2 -w` on scratch copy only when patching via `wx ... @ addr; wt patched_copy`).
4. Build diffs: verify `sha256sum` inequality, then diff function disassembly (`diff <(objdump -d v1) <(objdump -d v2)`, Diaphora, or BinDiff) to isolate patched functions.

## 2. Frozen-corpus and clean-room citation discipline

Inventory every supplied file/asset by origin, version/date, path, byte length, SHA-256, and transform tool/parent digest (freezing corpus bytes/paths unmodified and keeping notes/overrides in sidecars). Verify content format/coverage rather than labels, separate observations from schema/consumer deductions (marking unproved claims `Evidence gap:` rather than normative), bound line citations on LF-preserving definitions (or mapped binary byte offsets, never invented line numbers), and negative-test citation checkers on a mutated disposable copy.

Return triage metadata, quoted decompilation/disassembly evidence per question, scratch patch paths + byte deltas, or function-level build diffs (explicitly listing any blocked steps).
