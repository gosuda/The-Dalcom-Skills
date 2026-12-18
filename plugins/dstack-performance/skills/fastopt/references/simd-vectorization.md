# SIMD vectorization

Load when a hot arithmetic loop refuses compiler auto-vectorization, when reading Clang or GCC vectorization reports, or when a candidate proposes SSE2, AVX2, FMA, or NEON intrinsics. Let the compiler vectorize first and write intrinsics where it cannot.

Every intrinsic path needs a compile-time target guard, a runtime feature check, and a scalar fallback, because the binary runs on CPUs the build machine never saw. This reference explains and drafts; edits land through the normal coding path, and nothing touches remote. The job is done when the vector path is guarded by a compile-time target and a runtime feature check, the scalar fallback exists, and the speedup is measured on the target machine.

## What you need up front

- The hot loop or kernel. Required.
- The compiler and flags. Required, because vectorization reports differ between GCC and Clang.
- The deployment CPU range. Required before choosing the ISA level.

## Ask the compiler first

1. Check whether the loop vectorizes already. Clang prints remarks with `-Rpass`, `-Rpass-missed`, and `-Rpass-analysis`; GCC prints with `-fopt-info-vec`, `-fopt-info-vec-missed`, and `-fopt-info-vec-optimized`. Move on once the loop has a verdict with the reason.

```bash
clang -O2 -march=native -Rpass-missed=loop-vectorize src.c
gcc -O2 -march=native -fopt-info-vec-missed src.c
```

2. Fix the loop before reaching for intrinsics. The usual blockers and their fixes:

| Blocker | Fix |
|---------|-----|
| Loop-carried dependency | Restructure so iteration `i` reads only `i-1` or earlier |
| Early exit or data-dependent break | Move the exit into a mask or split the loop |
| Non-contiguous memory | Gather, scatter, or restructure to stride one |
| Possible aliasing | Add `__restrict` to the pointers |
| Unknown trip count | Keep a scalar tail loop |

```c
void addf(float *__restrict dst,
          const float *__restrict a, const float *__restrict b, size_t n) {
    for (size_t i = 0; i < n; i++)
        dst[i] = a[i] + b[i];
}
```

## Dispatch on the running CPU

3. Detect CPU features at runtime before any intrinsic path runs. Move on once dispatch selects the widest ISA the running CPU supports.

```c
#include <stdbool.h>

bool have_avx2(void) {
    return __builtin_cpu_supports("avx2");
}
```

For finer control, use `__cpuid` with `__builtin_cpu_supports` covering the common cases, and check `xgetbv` state through the compiler builtin for OS AVX support rather than reading registers by hand.

## The x86 kernels

4. Write the x86 paths. SSE2 moves four floats per `__m128`; AVX2 moves eight per `__m256`. Unaligned loads on modern x86 cost little, so use them unless profiling proves otherwise. Move on once each path compiles under its own feature guard and the tail stays correct.

```c
#include <immintrin.h>

#ifdef __AVX2__
void sum8_avx2(float *dst, const float *a, const float *b, int n) {
    int i = 0;
    for (; i + 8 <= n; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        __m256 vc = _mm256_add_ps(va, vb);
        _mm256_storeu_ps(dst + i, vc);
    }
    for (; i < n; i++)
        dst[i] = a[i] + b[i];
}
#endif
```

`<immintrin.h>` provides every x86 intrinsic through AVX-512; include it and skip the per-level headers.

### x86 vector types

| Type | Width | Elements |
|------|-------|----------|
| `__m128` | 128-bit | 4 x f32 |
| `__m128d` | 128-bit | 2 x f64 |
| `__m128i` | 128-bit | integer variants |
| `__m256` | 256-bit | 8 x f32 |
| `__m256d` | 256-bit | 4 x f64 |
| `__m256i` | 256-bit | integer variants |
| `__m512` | 512-bit | 16 x f32 |
| `__m512d` | 512-bit | 8 x f64 |
| `__m512i` | 512-bit | integer variants |

### Float intrinsics, SSE2 versus AVX2

| Operation | SSE2 (4 x f32) | AVX2 (8 x f32) |
|-----------|----------------|----------------|
| Aligned load | `_mm_load_ps` | `_mm256_load_ps` |
| Unaligned load | `_mm_loadu_ps` | `_mm256_loadu_ps` |
| Aligned store | `_mm_store_ps` | `_mm256_store_ps` |
| Unaligned store | `_mm_storeu_ps` | `_mm256_storeu_ps` |
| Add | `_mm_add_ps` | `_mm256_add_ps` |
| Subtract | `_mm_sub_ps` | `_mm256_sub_ps` |
| Multiply | `_mm_mul_ps` | `_mm256_mul_ps` |
| Divide | `_mm_div_ps` | `_mm256_div_ps` |
| FMA, needs FMA feature | `_mm_fmadd_ps` | `_mm256_fmadd_ps` |
| Min, max | `_mm_min_ps`, `_mm_max_ps` | `_mm256_min_ps`, `_mm256_max_ps` |
| Sqrt | `_mm_sqrt_ps` | `_mm256_sqrt_ps` |
| Broadcast | `_mm_set1_ps` | `_mm256_set1_ps` |
| Zero | `_mm_setzero_ps` | `_mm256_setzero_ps` |
| Compare equal | `_mm_cmpeq_ps` | `_mm256_cmp_ps(v, v, _CMP_EQ_OQ)` |
| Blend, needs SSE4.1 | `_mm_blend_ps` | `_mm256_blend_ps` |
| Shuffle | `_mm_shuffle_ps` | `_mm256_shuffle_ps` |
| Horizontal add | `_mm_hadd_ps`, SSE3 | `_mm256_hadd_ps` |

### AVX2 integer intrinsics

| Operation | 32-bit integer, 8 lanes |
|-----------|-------------------------|
| Load | `_mm256_loadu_si256` |
| Store | `_mm256_storeu_si256` |
| Add | `_mm256_add_epi32` |
| Multiply low | `_mm256_mullo_epi32` |
| And, or, xor | `_mm256_and_si256`, `_mm256_or_si256`, `_mm256_xor_si256` |
| Shift left or right | `_mm256_slli_epi32`, `_mm256_srli_epi32` |
| Gather | `_mm256_i32gather_epi32(base, idx, scale)` |
| Broadcast | `_mm256_set1_epi32` |
| Compare equal | `_mm256_cmpeq_epi32` |
| Blend by mask | `_mm256_blendv_epi8` |

FMA combines multiply and add and needs its own feature, so guard it:

```c
#if defined(__FMA__)
    __m256 vsum = _mm256_fmadd_ps(va, vb, vacc);
#endif
```

Compile the AVX2 translation unit with `-mavx2 -mfma`, or mark the single function:

```c
__attribute__((target("avx2,fma")))
void kernel_avx2(float *dst, const float *a, const float *b, int n) { }
```

## The ARM kernel and the final choice

5. Write the NEON path for ARM. NEON is baseline on AArch64, so no runtime check is needed there. Move on once the NEON path builds for `aarch64` and the 128-bit vector shape matches.

```c
#include <arm_neon.h>

void sum4_neon(float *dst, const float *a, const float *b, int n) {
    for (int i = 0; i + 4 <= n; i += 4) {
        float32x4_t va = vld1q_f32(a + i);
        float32x4_t vb = vld1q_f32(b + i);
        vst1q_f32(dst + i, vaddq_f32(va, vb));
    }
}
```

### ARM NEON types

| Type | Elements | Width |
|------|----------|-------|
| `uint8x16_t` | 16 x u8 | 128-bit |
| `uint32x4_t` | 4 x u32 | 128-bit |
| `int32x4_t` | 4 x i32 | 128-bit |
| `float32x4_t` | 4 x f32 | 128-bit |
| `float64x2_t` | 2 x f64 | 128-bit, AArch64 |

### NEON operations

| Operation | NEON (4 x f32) |
|-----------|----------------|
| Load | `vld1q_f32` |
| Store | `vst1q_f32` |
| Add, subtract | `vaddq_f32`, `vsubq_f32` |
| Multiply | `vmulq_f32` |
| FMA | `vfmaq_f32(acc, a, b)`, computes `acc + a*b` |
| Min, max | `vminq_f32`, `vmaxq_f32` |
| Abs, sqrt | `vabsq_f32`, `vsqrtq_f32` |
| Broadcast | `vdupq_n_f32` |
| Horizontal sum | `vaddvq_f32` |

6. Decide between intrinsics and compiler builtins. Reach for intrinsics when the code needs shuffles, gathers, or horizontal reduction that auto-vectorization will not find, or when the report from step 1 names a pattern the compiler refuses. Prefer compiler auto-vectorization plus builtins like `__builtin_popcount` for element-wise arithmetic. Move on once the choice is written next to the kernel.

7. Mind alignment where it matters. Heap buffers can be aligned with `aligned_alloc(32, ...)` for AVX2, and `posix_memalign` covers POSIX builds. Unaligned loads are correct everywhere and nearly free on recent x86, so pay for alignment only with a measurement. Move on once alignment claims carry the measurement that justifies them.

8. Measure on the target machine. Compare against the scalar baseline with the real data size and record the counters or timing. Move on once the speedup number exists and names the machine and build flags.

## Feature guards and dispatch

Compile one function for a wider target than the file:

```c
__attribute__((target("avx2,fma")))
void kernel_avx2(float *dst, const float *src, int n) { }

__attribute__((target("sse4.2")))
uint32_t crc32_sse42(const char *data, size_t len) { }
```

Runtime dispatch through an indirect resolver:

```c
__attribute__((ifunc("resolve_kernel")))
void kernel(float *dst, const float *src, int n);

static void *resolve_kernel(void) {
    __builtin_cpu_init();
    if (__builtin_cpu_supports("avx2")) return kernel_avx2;
    if (__builtin_cpu_supports("sse4.2")) return kernel_sse42;
    return kernel_scalar;
}
```

## When it breaks

- Illegal instruction on an older CPU: the intrinsic path ran without its feature check, or the file was compiled with a global `-mavx2`. Restore the dispatch and scope the flag to the function.
- Auto-vectorization still refuses the loop: read the analysis remark. It names the memory dependence or the exit, so fix the named cause before writing intrinsics.
- Results differ from the scalar path: reassociation or FMA changed rounding. Compile with the intended FP contract and state it, or keep strict scalar for that kernel.
- NEON path fails on 32-bit ARM: AArch32 NEON types differ. Use the `aarch64` types only under `__aarch64__` and provide an AArch32 variant.
- No speedup on the target: memory bandwidth may be the wall. Measure with the cache counters before tuning the vector code further.

## What you hand back

The guarded vector kernel with its scalar fallback, the dispatch check, and the measured speedup with the build flags and machine named.

## References

- Intel intrinsics guide: <https://www.intel.com/content/www/us/en/docs/intrinsics-guide/>
- ARM intrinsics pages: <https://developer.arm.com/architectures/instruction-sets/intrinsics/>
- Instruction timings: <https://uops.info/>
- Generated assembly: Compiler Explorer, <https://godbolt.org/>
