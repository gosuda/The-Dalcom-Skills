---
name: abi-and-calling-conventions
description: 'Use when explaining System V AMD64, ARM AAPCS, RISC-V psABI, stack frames, variadic calls, or FFI register rules. Not for the Rust FFI binding layer: use rust-ffi.'
---

# ABI and calling conventions

Resolve register maps, stack-frame alignment, callee-saved sets, and variadic rules at call boundaries on `System V AMD64`, `AAPCS64` (AArch64), or `RISC-V psABI RV64`, and confirm against compiler/disassembler output (`gcc -O2 -S -o - foo.c`, `objdump -d -M intel ./a.out`). Read-only chat answer (route Rust FFI wrappers to `rust-ffi`; stop on Windows x64, whose register order, 32-byte shadow space, and zero red zone differ from System V; ask for target triple if ABI cannot be inferred, and verify matching target ABIs on both sides of mixed builds).

## Register contract, stack frame, and variadics

| ABI | Integer args | FP/vector args | Return | Stack align at `call` | Callee-saved |
|---|---|---|---|---|---|
| System V AMD64 | `rdi, rsi, rdx, rcx, r8, r9` | `xmm0..xmm7` | `rax` (`rdx` 128-bit), `xmm0` | 16 B before `call` (`rsp % 16 == 8` at callee entry); 128 B Linux leaf red zone | `rbx, rbp, r12..r15, rsp` |
| AAPCS64 | `x0..x7` | `v0..v7` | `x0, x1` or `v0` | 16 B | `x19..x28, x29 (fp), sp`, low 64 bits of `v8..v15` |
| RISC-V psABI RV64 | `a0..a7` | `fa0..fa7` | `a0, a1` (`fa0` float) | 16 B | `s0..s11, sp` (`fs0..fs11` hard-float) |

- Spill args past register slots onto the stack (lowest addresses above `sp`, below locals, saved `fp`, and return address). Link registers (`x30`/`ra`) and System V return-address pushes are call-clobbered unless saved in non-leaf prologues (note AArch32 Thumb function pointers set bit 0).
- Diagnose corrupted float args as missing prototypes (`float` promoted to `double`) and corrupted callee-saved registers as missing save/restore or inline-asm clobbers.
- Variadic (`...`) calls: on System V AMD64, caller sets `al` to vector-register count (`0..8`) and prologue spills the register save area for `va_start`; prefer typed boundary wrappers over raw `va_arg` at FFI seams and read promoted `va_arg` types.

Return the ABI row, top-down frame layout, variadic rule (when applicable), and proving compiler/disassembler command.
