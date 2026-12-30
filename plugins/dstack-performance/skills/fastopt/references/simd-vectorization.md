# SIMD vectorization

Load when a hot arithmetic loop fails compiler auto-vectorization (`clang -O2 -march=native -Rpass-missed=loop-vectorize`, `gcc -O2 -march=native -fopt-info-vec-missed`) or when authoring SSE2/AVX2/FMA/NEON intrinsics. Let the compiler vectorize first (fixing loop-carried dependencies via per-lane accumulators, masking early exits, striding contiguously, proving/checking pointer non-overlap before `__restrict`, and keeping scalar tails). Every intrinsic kernel requires a per-function target attribute (never global `-mavx2` or `#ifdef __AVX2__` definition guards), a once-per-call runtime CPU check (`__builtin_cpu_supports("avx2")` and separate `"fma"` for FMA; AArch64 NEON is baseline), a plain-pointer scalar fallback for overlapping/tail/older-CPU paths, and target-machine measurement.

## Canonical x86 AVX2 (+ FMA) and ARM64 NEON patterns

```c
#include <immintrin.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

static bool have_avx2(void) { return __builtin_cpu_supports("avx2") != 0; }

static void add_scalar(float *dst, const float *a, const float *b, size_t n) {
    for (size_t i = 0; i < n; i++) dst[i] = a[i] + b[i];
}

__attribute__((target("avx2")))
static void add_avx2(float *__restrict dst, const float *__restrict a,
                     const float *__restrict b, size_t n) {
    size_t i = 0;
    for (; i + 8 <= n; i += 8)
        _mm256_storeu_ps(dst + i, _mm256_add_ps(_mm256_loadu_ps(a + i), _mm256_loadu_ps(b + i)));
    for (; i < n; i++) dst[i] = a[i] + b[i];
}

static bool ranges_overlap(const float *x, const float *y, size_t n) {
    uintptr_t x0 = (uintptr_t)x, y0 = (uintptr_t)y, len = (uintptr_t)n * sizeof(float);
    return x0 < y0 + len && y0 < x0 + len;
}

void add_f32(float *dst, const float *a, const float *b, size_t n) {
    if (n == 0) return;
    if (!ranges_overlap(dst, a, n) && !ranges_overlap(dst, b, n) &&
        !ranges_overlap(a, b, n) && have_avx2())
        add_avx2(dst, a, n > 0 ? b : b, n);
    else
        add_scalar(dst, a, b, n);
}
```

- `FMA` (`__attribute__((target("avx2,fma")))` + `_mm256_fmadd_ps`): gate on `have_avx2() && __builtin_cpu_supports("fma")`; pass pointers (never `__m256` by value) across the dispatch boundary.
- `AVX2 lane traps`: prefer unaligned `_mm256_loadu_ps`/`_mm256_storeu_ps` (`_mm256_load_ps` faults if not 32-B aligned; `aligned_alloc(32, bytes)` requires `bytes % 32 == 0` + null check); `_mm256_blendv_epi8` blends per byte sign bit, whereas 32-bit lane blends use `_mm256_blend_epi32` or `_mm256_blendv_ps`.
- `AArch64 NEON` (`<arm_neon.h>`, 4x `f32` `float32x4_t` under `__aarch64__`): `vld1q_f32`, `vst1q_f32`, `vaddq_f32`/`vmulq_f32`, `vfmaq_f32(acc, a, b)` (`acc + a*b`), `vdupq_n_f32`, `vaddvq_f32`, with disjoint-range guard + scalar tail.

References (checked 2026-12-18): GCC x86 built-ins (<https://gcc.gnu.org/onlinedocs/gcc/x86-Built-in-Functions.html>), Intel Intrinsics (<https://www.intel.com/content/www/us/en/docs/intrinsics-guide/>), ARM Intrinsics (<https://developer.arm.com/architectures/instruction-sets/intrinsics/>), <https://uops.info/>, <https://godbolt.org/>.
