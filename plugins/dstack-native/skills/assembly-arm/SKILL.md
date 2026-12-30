---
name: assembly-arm
description: 'Use when reading or writing AArch64 or AArch32 Thumb assembly, inline asm in C, AAPCS64 register roles, or NEON and SVE vector code. Not for ABI detail across ISAs: use abi-and-calling-conventions.'
---

# ARM and AArch64 assembly

Read compiler output (`aarch64-linux-gnu-gcc -O2 -S foo.c -o foo.s`, `aarch64-linux-gnu-objdump -d a.out`) and draft valid AArch64 (`aarch64-linux-gnu`) or 32-bit Thumb (`arm-none-eabi -mthumb`) assembly, inline asm, and NEON SIMD loops. Consult `references/reference.md` for condition codes, wider A64/Thumb instructions, and NEON intrinsic categories.

## Register roles, prologues, and load/store rules

| Registers | Role |
|---|---|
| `x0..x7` (`w0..w7` 32-bit) | Caller-saved args and return values |
| `x8` / `x9..x15` / `x16..x17` (`ip0..ip1`) | Indirect result or Linux syscall (`x8`); caller-saved temporaries; veneer call scratch |
| `x18` | Platform-reserved: never touch |
| `x19..x28`, `x29` (`fp`), `x30` (`lr`), `sp` | Callee-saved (`x19..x28`); frame pointer; link register; 16-byte-aligned stack pointer |
| `v0..v7` (`q/d/s`) / `v8..v15` | Caller-saved FP/SIMD args+returns / callee-saved (low 64 bits only) |

Arithmetic operates strictly on registers (`add`, `mul`, `madd`, `sdiv`, `udiv`, `cmp`, `cbz`, `blr`, `ret`, `adrp` + `:lo12:`); memory moves through `ldr`/`ldrb`/`strb`/`ldp`/`stp`. Non-leaf functions save `x29, x30` and touched callee-saved pairs in 16-byte multiples (`stp x29, x30, [sp, #-32]!` ... `ldp x29, x30, [sp], #32; ret`).

## Optimizer-safe inline asm, NEON/SVE, and platform traps

- Inline asm: declare exact input/output constraints, `volatile` when side-effecting (`__asm__ volatile("mrs %0, cntvct_el0" : "=r"(val));`), `"memory"` clobbers on memory side effects, and touched register clobbers so `-O2` never deletes or misorders it.
- Vectorization: use `<arm_neon.h>` (`vld1q_f32`, `vaddq_f32`, `vst1q_f32`) with an exact scalar tail (`for (; i < n; i++)`). Guard SVE behind hardware feature checks with a NEON fallback; Cortex-M lacks NEON (use scalar or DSP extensions).
- Apple silicon uses 16 KiB pages (`sysconf(_SC_PAGESIZE)`, never hardcoded `4096`) and 128-byte cache lines; use Accelerate/Metal rather than undocumented AMX.

Return target-verified assembly or inline asm with register roles, 16-byte `sp` alignment, and justified clobbers.
