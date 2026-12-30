# build.toml multi-target CPU compilation

`kernel-builder` compiles each `[kernel.*]` table in `build.toml` as an isolated translation unit with its own `cxx-flags` into one multi-ISA wheel. Every section requires `backend = "cpu"`, `depends = ["torch"]`, `include = ["<kernel>_cpu"]` (not added implicitly), and `src = [...]`; omit `cxx-flags` on the generic fallback section so it holds zero SIMD intrinsics.

## 1. `build.toml` templates and ISA flag sets

- Generic base (`[kernel.<name>_cpu]`): `*_cpu_torch.cpp`, `*_cpu.{cpp,hpp}`, `cpu_features.hpp` (no `cxx-flags`).
- Optional AVX2 element-wise (`[kernel.<name>_cpu_avx2]`): `cxx-flags = ["-mavx2", "-mfma", "-fopenmp", "-mf16c"]`.
- Element-wise AVX512 (`rmsnorm`): `cxx-flags = ["-mfma", "-fopenmp", "-mf16c", "-mavx512f", "-mavx512bf16", "-mavx512vl"]`.
- GEMM / attention AVX512 + AMX (`quantization-gptq`, `flash-attn2`, `megablocks` — include `-mamx-*` for conditional AMX/CPUID defs and nibble ops):
  `cxx-flags = ["-mfma", "-fopenmp", "-mf16c", "-mavx512f", "-mavx512bf16", "-mavx512vl", "-mavx512dq", "-mavx512bw", "-mavx512vbmi", "-mamx-tile", "-mamx-bf16", "-mamx-int8"]`

Example (`quantization-gptq`):
```toml
[general]
name = "quantization-gptq"
license = "MIT"
version = 1
backends = ["cpu"]

[general.hub]
repo-id = "kernels-community/quantization-gptq"

[torch]
src = ["torch-ext/torch_binding.cpp"]

[kernel.gptq_cpu]
backend = "cpu"
depends = ["torch"]
include = ["gptq_cpu"]
src = ["gptq_cpu/gptq_cpu_torch.cpp", "gptq_cpu/gptq_cpu.cpp", "gptq_cpu/gptq_cpu.hpp", "gptq_cpu/cpu_features.hpp"]

[kernel.gptq_cpu_avx512]
backend = "cpu"
cxx-flags = ["-mfma", "-fopenmp", "-mf16c", "-mavx512f", "-mavx512bf16", "-mavx512vl", "-mavx512dq", "-mavx512bw", "-mavx512vbmi", "-mamx-tile", "-mamx-bf16", "-mamx-int8"]
depends = ["torch"]
include = ["gptq_cpu"]
src = ["gptq_cpu/gptq_avx512.cpp", "gptq_cpu/gptq_avx512.hpp"]
```

## 2. `at::vec::Vectorized` `CPU_CAPABILITY_AVX512` trap and `.so` verification

`<ATen/cpu/vec/vec.h>` selects `vec512.h` + 16-wide Sleef transcendentals ONLY when `CPU_CAPABILITY_AVX512` is defined (`-mavx512f` / `-march=native` alone defines `__AVX512F__`, silently dropping `at::vec` to scalar `vec_base.h` + `std::expf` at ~2x slowdown). Any TU using `at::vec` must either `#define CPU_CAPABILITY_AVX512` before `#include <ATen/cpu/vec/vec.h>` or pass `"-DCPU_CAPABILITY_AVX512"` (optionally alongside `"-DCPU_CAPABILITY=AVX512"`) in `cxx-flags`.

Verify emitted vector instructions and Sleef linkage after build (`%zmm` == `0` or `U expf@GLIBC` indicates scalar fallback):
```bash
objdump -d *.so | grep -c '%zmm'
nm -C *.so | grep -i sleef
```

Op registration (`torch-ext/torch_binding.cpp`): register via `TORCH_LIBRARY_EXPAND(TORCH_EXTENSION_NAME, ops)` + `REGISTER_EXTENSION(TORCH_EXTENSION_NAME)` using `torch::kCPU` (or `c10::DispatchKey::CompositeExplicitAutograd` for device-routing ops like `rmsnorm`).
