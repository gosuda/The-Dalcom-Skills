---
name: assembly-x86
description: 'Use when reading GCC or Clang x86-64 assembly, writing inline asm, decoding AT&T syntax, or applying System V AMD64 register rules. Not for SIMD intrinsic selection.'
---

# x86-64 assembly

Read GCC/Clang disassembly (`gcc -O2 -S -fverbose-asm foo.c -o foo.s`, `objdump -d -M intel foo.o`) and author valid x86-64 assembly or extended inline asm without mixing AT&T (`mov %rax, %rbx`) and Intel (`-masm=intel`: `mov rbx, rax`) syntax or System V AMD64 (Linux/macOS) and Microsoft x64 ABIs. Consult `references/reference.md` for full instruction tables, `rflags`, Jcc mnemonics, and prologues.

## System V AMD64 registers, 16-byte alignment, and red zone

- Caller-saved args: integer/pointer `rdi, rsi, rdx, rcx, r8, r9` (then stack); FP/SIMD `xmm0..xmm7` (`xmm8..xmm15` caller-saved scratch). Returns: `rax` (`rdx` second), `xmm0`. Scratch: `r10, r11`.
- Callee-saved: `rbx, rbp, r12..r15`, plus `rsp`. Preserve across calls in callee-saved registers or stack spills.
- Alignment & red zone: `rsp` MUST be 16-byte aligned before every `call` (`call` pushes 8 B, so `push rbp; mov rbp, rsp; sub rsp, 16` restores 16-B alignment). State whether leaf code uses the 128-byte red zone below `rsp` (kernel/interrupt builds pass `-mno-red-zone`).
- Core idioms: `lea 8(%rdi), %rax` (address arithmetic without deref), `test %rax, %rax` (zero check), `sete %al` / `cmovne %rdx, %rax` (branchless select), `<xmmintrin.h>` SSE / `<emmintrin.h>` SSE2 / `<immintrin.h>` AVX..AVX-512.

## Optimizer-safe extended inline asm

Declare every output (`=r`, `+m`, `=a`..`=d`), input (`r`, `m`, `i`, `"0"`), `volatile` when side-effecting, and `"memory"` / `"cc"` clobbers so `-O2` cannot break the block (`lock` prefixes require a `+m` memory operand, never a register):

```c
static inline int atomic_incr(int *p) {
    int ret;
    __asm__ volatile("lock xaddl %0, %1" : "=r"(ret), "+m"(*p) : "0"(1) : "cc");
    return ret;
}
```

Return annotated assembly or inline asm naming the compiler, syntax, ABI, register roles, stack alignment/red-zone choice, and clobber rationale.
