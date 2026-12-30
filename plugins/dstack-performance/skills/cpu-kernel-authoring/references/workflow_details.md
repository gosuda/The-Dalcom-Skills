# Workflow details (CPU kernels)

## 1. Analysis and design

1. Parse target PyTorch op shapes, dtypes, math class (element-wise, reduction, GEMM, attention), memory stride, and arithmetic intensity (`FLOPs/byte`), then run `python scripts/analyze_op.py --op <op_name> --shapes <shapes>`.
2. Consult `references/`: `implementation_reference.md` (C++ templates, `Unroll<N>`, `tinygemm`), `build_system.md` (`build.toml`), `runtime_dispatch.yaml`, `correctness.yaml`, `simd_optimization_patterns.yaml`, `quantized_gemm_patterns.yaml`, `brgemm_patterns.yaml`, `memory_patterns.yaml`, `threading_patterns.yaml`, `dtype_optimizations.yaml`, `optimization_levels.yaml`, `huggingface-kernels-integration.md`.
3. Enforce `correctness.yaml` invariants: unaligned `_mm512_loadu_*`/`_mm512_storeu_*`, one ISA tier per translation unit, non-multiple-of-16 scalar tails, `registration.h` in `torch_binding.cpp`, and per-kernel namespaced `cpu_features.hpp`.

## 2. Trial loop and `trial_manager.py`

Initialize once via `python scripts/trial_manager.py init <kernel_name> <baseline_file>`. For each trial up to `max_trials` (every configured trial runs unless `early_stop_speedup` is exceeded):
1. Edit kernel & validate (`python scripts/validate_cpu_kernel.py .`; validation fixes in place without spending a trial).
2. Build & install: `kernel-builder build --release && pip install dist/*.whl --force-reinstall --no-deps`.
3. Save: `python scripts/trial_manager.py save <kernel_name> <kernel_dir> [--parent <parent_id>] --strategy "..."` (omit `--parent` on `t0`).
4. Benchmark (`t0` measures baseline; `t1+` reuses `trial_manager.py baseline-us <kernel_name>`):
   `python scripts/benchmark_cpu.py baseline.py --kernel-package my_kernel --op my_kernel.forward [--baseline-us <cached>]`
5. Record: `python scripts/trial_manager.py result <kernel_name> <trial_id> --correctness <pass|fail> --speedup <f> --baseline_us <f> --kernel_us <f>` (inspect `status` / `best`; export winner via `finalize <kernel_name> <output_path>`).

Next-trial decision rules:
- Speedup > `early_stop_speedup`: sole valid early stop.
- Speedup improved: advance on current branch; regressed: branch from `best` with a new strategy; `>=2`-trial plateau: switch algorithm (`tinygemm` vs `brgemm` or blocking); `max_trials` reached: stop.
- Correctness failed: fix alignment/tail on current branch using the reported leaf path (e.g., `output[1]`).
- Hardware counters (`python scripts/cpu_profiler.py --kernel-package my_kernel --op my_kernel.forward`, run after `t1` when `perf_stat_enabled` and on plateaus): `IPC < 1.0` + high cache misses -> add `_mm_prefetch` or shrink tile (`references/memory_patterns.yaml`; low IPC alone is normal on pure AVX512 FMA loops); L1 miss `>10%` -> fit `48 KB` L1 tile; LLC miss `>20%` -> block within `1 MB` L2; high branch misses -> replace scalar branches with SIMD masks.

## 3. `benchmark_cpu.py` tolerances and self-check

Baseline defines `get_inputs()` plus `get_reference_output()` or `Model`. Comparator walks tuples/lists/dicts recursively checking type/len/keys/dtype/shape and per-dtype tolerances: `0.5 ulp` relative (`bf16`/`fp16`), `atol=1e-6, rtol=1e-5` (`fp32`), `atol=1e-12, rtol=1e-9` (`fp64`), exact (`int`/`bool`), overridable via `--atol`/`--rtol` when reassociation order differs. Times median via `Timer.blocked_autorange(min_run_time=2.0)`. `python scripts/benchmark_cpu.py --self-check` verifies tuple/bf16/scalar-vs-tensor failure detection (`1` on mismatch, `2` fail-closed if PyTorch is absent).
