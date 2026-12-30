---
name: cpu-kernel-authoring
description: 'Use when writing, optimizing, or benchmarking a C++ CPU kernel with AVX2 or AVX512 intrinsics for the Hugging Face kernels ecosystem. Not for CUDA kernels.'
disable-model-invocation: true
---

# CPU kernel authoring

Author, validate, and optimize AVX2/AVX512 C++ CPU kernels for the Hugging Face `kernels` ecosystem against a PyTorch `baseline.py` (non-CUDA; requires Python `>=3.11`, `kernel-builder`, `pip`, PyYAML, `numactl`, AVX512 C++ compiler, PyTorch, and optional `perf`). Touch only `.cpp`/`.hpp`, `torch_binding.cpp`, `build.toml`, `dist/`, `trials/<kernel_name>/`, and `output/`; use `scripts/benchmark_cpu.py` as the sole timing/correctness oracle.

## Phase 1: tiered correctness (`t0`)

1. Read `scripts/config.yaml` (`max_trials`, `early_stop_speedup`, `perf_stat_enabled`, `build_command`, `install_command`; halt if missing).
2. Run `python scripts/analyze_op.py --op <op_name> --shapes <shapes>` and read `references/workflow_details.md` (classifying unrecognized ops manually as element-wise, reduction, GEMM, or attention).
3. Initialize trials: `python scripts/trial_manager.py init <kernel_name> <baseline_file>` (`<kernel_name>` must be a single directory token).
4. Author generic ATen fallback tier (`<kernel>_cpu/cpu_features.hpp`, `<kernel>_cpu.cpp`, `<kernel>_cpu_torch.cpp`, `torch-ext/torch_binding.cpp` via `registration.h`, and `build.toml` with `include = ["<kernel>_cpu"]` per tier) using `references/{runtime_dispatch.yaml,build_system.md,implementation_reference.md,correctness.yaml}`, and clear `python scripts/validate_cpu_kernel.py <kernel_dir>`.
5. Build/install (`kernel-builder build --release` + `pip install dist/*.whl --force-reinstall --no-deps`), confirm `python -c "import <package>"`, and verify `python scripts/benchmark_cpu.py <baseline_file> --kernel-package <package> --op <package>.<function>` (0.5 ulp bf16/fp16, `1e-6/1e-5` fp32, `1e-12/1e-9` fp64, exact int/bool; widen `--atol/--rtol` only for legitimate accumulation-order diffs recorded in `--strategy`).
6. Add `<kernel>_cpu/<kernel>_avx512.cpp` with dedicated `cxx-flags` (`-mavx512f -mavx512bf16 -mavx512vl -fopenmp`, plus `-mavx512dq -mavx512bw -mavx512vbmi -mamx-tile -mamx-bf16 -mamx-int8` for GEMM; add AVX2 only when element-wise wins), re-verify steps 4-5, and record `t0` via `trial_manager.py save` + `result --correctness pass`.

## Phase 2: NUMA-pinned AVX512 trial tree and finalization

1. Pin all benchmarks: `numactl --cpunodebind=0 --membind=0 python scripts/benchmark_cpu.py ... --baseline-us <cached>` (`trial_manager.py baseline-us <kernel_name>`). If `perf_stat_enabled`, run `python scripts/cpu_profiler.py --kernel-package <package> --op <package>.<function>` once (reading IPC alongside L1/LLC miss rates).
2. Iterate single-variable trials up to `max_trials` (or `speedup > early_stop_speedup`) using `references/{optimization_strategies.md,simd_optimization_patterns.yaml,memory_patterns.yaml,threading_patterns.yaml,dtype_optimizations.yaml,brgemm_patterns.yaml,quantized_gemm_patterns.yaml,optimization_levels.yaml}`: branch regressions from `trial_manager.py best`, gate small-tensor slowdowns to ATen via `num_tokens`, and pivot algorithm/layout/fusion after 2 plateaued trials.
3. Run `python scripts/trial_manager.py finalize <kernel_name> output/` and one uncached NUMA-pinned `benchmark_cpu.py` run (consulting `references/huggingface-kernels-integration.md` for Hub packaging), then return sources, wheel, trial tree, correctness tolerances, and NUMA-pinned speedup.
