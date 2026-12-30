# Implementation reference

C++ templates for AVX2/AVX512/AMX CPU kernels with PyTorch dispatch.

| Kernel type | Examples | Pattern |
|---|---|---|
| Element-wise | RMSNorm, activations | Direct AVX512 unaligned loops + `FP32Vec16`/`BF16Vec32` wrappers + ATen fallback |
| GEMM | Quantized GEMM, MoE | `parallel_2d` + `Unroll<N>` + `tinygemm` (`M <= 4`) / `brgemm` (`M > 4`; full-B pre-dequant `M > 100`) |
| Attention | Flash-Attention | Tiled attention using `brgemm` matmul blocks |

Layout: `my_kernel/{build.toml, torch-ext/torch_binding.cpp, my_kernel_cpu/{cpu_features.hpp, my_kernel_cpu.{hpp,cpp}, my_kernel_cpu_torch.cpp, my_kernel_avx512.{hpp,cpp}}}`.

## 1. Per-kernel namespaced CPUID + OS XCR0 detection (`cpu_features.hpp`)

Keep `CPUFeatures` inside `my_kernel_cpu` to prevent ODR collisions across loaded extensions, and check CPUID silicon bit + XCR0 OS ZMM save (`0xe6`) + sub-leaf 1 BF16:

```cpp
#pragma once
#include <cpuid.h>

namespace my_kernel_cpu {
class CPUFeatures {
public:
    static bool hasAVX2() {
        unsigned int eax, ebx, ecx, edx;
        return __get_cpuid_count(7, 0, &eax, &ebx, &ecx, &edx) && ((ebx >> 5) & 1);
    }
    static bool hasAVX512BF16() {
        unsigned int eax, ebx, ecx, edx;
        if (!__get_cpuid_count(7, 0, &eax, &ebx, &ecx, &edx) || !((ebx >> 16) & 1)) return false;
        unsigned int xcr0_lo, xcr0_hi;
        asm volatile("xgetbv" : "=a"(xcr0_lo), "=d"(xcr0_hi) : "c"(0));
        if ((xcr0_lo & 0xe6) != 0xe6) return false;
        return __get_cpuid_count(7, 1, &eax, &ebx, &ecx, &edx) && ((eax >> 5) & 1);
    }
    static bool hasAMX() {
        unsigned int eax, ebx, ecx, edx;
        return __get_cpuid_count(7, 0, &eax, &ebx, &ecx, &edx) && ((edx >> 24) & 1);
    }
};
}  // namespace my_kernel_cpu
```

## 2. Runtime dispatch, Python bridge, and Torch registration

```cpp
// my_kernel_cpu.cpp (ATen fallback also serves as numeric oracle)
#include "cpu_features.hpp"
#include "my_kernel_avx512.hpp"
#include <torch/torch.h>

namespace my_kernel_cpu {
void my_kernel_forward(torch::Tensor& output, const torch::Tensor& input, const torch::Tensor& weight, float eps) {
    if (CPUFeatures::hasAVX512BF16()) {
        avx512::my_kernel_impl(output, input, weight, eps);
    } else {
        auto variance = input.to(torch::kFloat32).pow(2).mean(-1, true);
        output = input * torch::rsqrt(variance + eps) * weight;
    }
}
}  // namespace my_kernel_cpu

// my_kernel_cpu_torch.cpp
torch::Tensor my_kernel_cpu_forward(torch::Tensor input, torch::Tensor weight, float eps) {
    auto output = torch::empty_like(input);
    my_kernel_cpu::my_kernel_forward(output, input, weight, eps);
    return output;
}

// torch-ext/torch_binding.cpp (use CompositeExplicitAutograd instead of torch::kCPU for rmsnorm)
#include "registration.h"
#if defined(CPU_KERNEL)
torch::Tensor my_kernel_cpu_forward(torch::Tensor input, torch::Tensor weight, float eps);
#endif
TORCH_LIBRARY_EXPAND(TORCH_EXTENSION_NAME, ops) {
    ops.def("forward(Tensor input, Tensor weight, float eps) -> Tensor");
    ops.impl("forward", torch::kCPU, &my_kernel_cpu_forward);
}
REGISTER_EXTENSION(TORCH_EXTENSION_NAME)
```

## 3. Element-wise AVX512 kernel and vector wrappers

Use unaligned `_mm512_loadu_ps`/`_mm512_storeu_ps` (PyTorch pointers are not guaranteed 64B-aligned) and broadcast scalar `inv_rms` outside the vector loop:

```cpp
#include <immintrin.h>
#include <torch/torch.h>
#include <omp.h>

namespace my_kernel_cpu::avx512 {
constexpr int VEC_ELEM_NUM = 16;

struct FP32Vec16 {
    __m512 reg;
    FP32Vec16(float v) : reg(_mm512_set1_ps(v)) {}
    FP32Vec16(__m512 r) : reg(r) {}
    FP32Vec16 operator*(const FP32Vec16& o) const { return FP32Vec16(_mm512_mul_ps(reg, o.reg)); }
    FP32Vec16 operator+(const FP32Vec16& o) const { return FP32Vec16(_mm512_add_ps(reg, o.reg)); }
    float reduce_sum() const { return _mm512_reduce_add_ps(reg); }
};

struct BF16Vec32 {
    __m512i reg;
    BF16Vec32(__m512i r) : reg(r) {}
    void convert(FP32Vec16& lo, FP32Vec16& hi) const {
        lo = FP32Vec16(_mm512_cvtpbh_ps((__m256bh)_mm512_castsi512_si256(reg)));
        hi = FP32Vec16(_mm512_cvtpbh_ps((__m256bh)_mm512_extracti64x4_epi64(reg, 1)));
    }
};

void rmsnorm_impl(torch::Tensor& output, const torch::Tensor& input, const torch::Tensor& weight, float eps) {
    auto num_tokens = input.size(0), hidden_size = input.size(1);
    auto *input_data = input.data_ptr<float>(), *weight_data = weight.data_ptr<float>(), *output_data = output.data_ptr<float>();

    #pragma omp parallel for schedule(static)
    for (int64_t i = 0; i < num_tokens; ++i) {
        const float* x = input_data + i * hidden_size;
        float* y = output_data + i * hidden_size;
        __m512 sum_sq = _mm512_setzero_ps();
        int64_t j = 0;
        for (; j + VEC_ELEM_NUM <= hidden_size; j += VEC_ELEM_NUM) {
            __m512 v = _mm512_loadu_ps(x + j);
            sum_sq = _mm512_fmadd_ps(v, v, sum_sq);
        }
        float variance = _mm512_reduce_add_ps(sum_sq);
        for (; j < hidden_size; ++j) variance += x[j] * x[j];
        float inv_rms = 1.0f / sqrtf(variance / hidden_size + eps);
        __m512 inv_rms_vec = _mm512_set1_ps(inv_rms);
        for (j = 0; j + VEC_ELEM_NUM <= hidden_size; j += VEC_ELEM_NUM) {
            _mm512_storeu_ps(y + j, _mm512_mul_ps(_mm512_mul_ps(_mm512_loadu_ps(x + j), inv_rms_vec), _mm512_loadu_ps(weight_data + j)));
        }
        for (; j < hidden_size; ++j) y[j] = x[j] * inv_rms * weight_data[j];
    }
}
}  // namespace my_kernel_cpu::avx512
```

## 4. GEMM building blocks (`Unroll`, `tinygemm`, `parallel_2d`, `brgemm` switch)

```cpp
#define ALWAYS_INLINE __attribute__((always_inline)) inline

template <int n>
struct Unroll {
    template <typename Func, typename... Args>
    ALWAYS_INLINE void operator()(const Func& f, Args... args) const {
        Unroll<n - 1>{}(f, args...);
        f(std::integral_constant<int, n - 1>{}, args...);
    }
};
template <>
struct Unroll<1> {
    template <typename Func, typename... Args>
    ALWAYS_INLINE void operator()(const Func& f, Args... args) const {
        f(std::integral_constant<int, 0>{}, args...);
    }
};

template <typename scalar_t, int BLOCK_M, int BLOCK_N>
struct tinygemm_kernel_nn {
    static inline void apply(...) { static_assert(sizeof(scalar_t) == 0, "unsupported"); }
};

template <int BLOCK_M, int BLOCK_N>
struct tinygemm_kernel_nn<at::BFloat16, BLOCK_M, BLOCK_N> {
    static inline void apply(
        const at::BFloat16* __restrict__ A, const unsigned char* __restrict__ B, at::BFloat16* __restrict__ C,
        const uint8_t* __restrict__ Bz, const at::BFloat16* __restrict__ Bs,
        int64_t K, int blocksize, int64_t lda, int64_t ldb, int64_t ldc, int64_t strideBz, int64_t strideBs
    ) {
        constexpr int COLS = BLOCK_N / 16;
        __m512 vc[BLOCK_M * COLS] = {};  // fp32 accumulators; convert to bf16 once at store
        auto compute = [&](auto i, int k) { /* nibble split + zero sub + LUT -> bf16; _mm512_dpbf16_ps (2 pairs/step) */ };
        auto scale_and_store = [&](auto i) { /* group scale fmadd, fp32 -> bf16 store */ };
        for (int64_t k = 0, K2 = K >> 1; k < K2; ++k) Unroll<BLOCK_M * COLS>{}(compute, (int)k);
        Unroll<BLOCK_M * COLS>{}(scale_and_store);
    }
};

inline int adjust_num_threads(int m) {
    int nth = at::get_num_threads();
    return (m == 1) ? 1 : std::max(1, (nth >> 1) * 2);
}
inline int div_up(int a, int b) { return (a + b - 1) / b; }

template <typename func_t>
inline void parallel_2d(int m, int n, const func_t& f) {
    int nth = adjust_num_threads(m), nth_m = 1, nth_n = nth;
    while (nth_m < nth && nth_m * 2 <= m) { nth_m *= 2; nth_n = nth / nth_m; }
    #pragma omp parallel num_threads(nth)
    {
        int tid = omp_get_thread_num(), tm = tid / nth_n, tn = tid % nth_n;
        int m0 = tm * div_up(m, nth_m), m1 = std::min(m, (tm + 1) * div_up(m, nth_m));
        int n0 = tn * div_up(n, nth_n), n1 = std::min(n, (tn + 1) * div_up(n, nth_n));
        if (m0 < m1 && n0 < n1) f(m0, m1, n0, n1);
    }
}

// Dispatch M <= 4 to fused tinygemm, M > 4 to oneDNN brgemm (pre-dequant all B when M > 100),
// and always call at::native::cpublas::brgemm_release() after brgemm parallel_2d completes.
```
