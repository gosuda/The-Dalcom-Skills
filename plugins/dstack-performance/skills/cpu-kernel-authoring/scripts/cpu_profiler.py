#!/usr/bin/env python3
"""
Profile a CPU kernel using perf stat hardware counters.

Collects IPC, cache misses, branch mispredictions and maps bottlenecks to
optimization patterns. Use when speedup plateaus or you need guidance on
which optimization to try next.

Usage:
    python scripts/cpu_profiler.py --kernel-package my_kernel --op my_kernel.forward --baseline baseline.py
    python scripts/cpu_profiler.py --kernel-package my_kernel --op my_kernel.forward --baseline baseline.py --warmup 10 --iters 50
"""

from __future__ import annotations

import argparse
import math
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import load_config as _load_config

_CFG = _load_config()


@cache
def _find_perf_binary():
    """Find a working perf binary, handling kernel version mismatches."""
    import glob

    # The distro wrapper resolves the perf build matching the running kernel; use it when it works.
    try:
        result = subprocess.run(
            ["perf", "stat", "echo", "test"],
            capture_output=True, timeout=10, check=False,
        )
        if result.returncode == 0:
            return "perf"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # The wrapper fails after a kernel upgrade without matching linux-tools; a versioned binary still runs.
    perf_candidates = sorted(glob.glob("/usr/lib/linux-tools/*/perf"), reverse=True)
    for candidate in perf_candidates:
        try:
            result = subprocess.run(
                [candidate, "stat", "echo", "test"],
                capture_output=True, timeout=10, check=False,
            )
            if result.returncode == 0:
                return candidate
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue

    return None


def _run_workload(package: str, op: str, baseline: str, warmup: str, iters: str) -> None:
    import torch
    from benchmark_cpu import _load_kernel_func, _load_module

    func = _load_kernel_func(package, op)
    if baseline:
        inputs = _load_module(Path(baseline), "baseline").get_inputs()
    else:
        inputs = [torch.randn(1024, 4096, dtype=torch.bfloat16)]
    torch.set_num_threads(torch.get_num_threads())
    with torch.no_grad():
        for _ in range(int(warmup) + int(iters)):
            func(*inputs)


def run_perf_stat(package: str, op_path: str, warmup: int, iters: int, baseline_file: Path | None) -> dict[str, float]:
    """Run the requested workload in a separate process under perf."""
    if iters <= 0 or warmup < 0:
        sys.exit("--iters must be positive and --warmup nonnegative")
    counters = (
        "task-clock", "cycles", "instructions", "cache-references", "cache-misses",
        "L1-dcache-loads", "L1-dcache-load-misses", "LLC-loads", "LLC-load-misses",
        "branch-instructions", "branch-misses", "page-faults",
    )
    perf_bin = _find_perf_binary()
    if perf_bin is None:
        sys.exit("Profiling unavailable. No working perf binary.")
    cmd = [
        perf_bin, "stat", "-e", ",".join(counters), "--", sys.executable, __file__,
        "--run-workload", package, op_path, str(baseline_file or ""), str(warmup), str(iters),
    ]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=300, env={**os.environ, "LC_ALL": "C"},
        )
    except subprocess.TimeoutExpired:
        sys.exit("Profiling unavailable. perf stat timed out after 300s.")
    if result.returncode:
        sys.exit(f"Profiling unavailable. perf stat exited {result.returncode}.\n{result.stderr}")
    return _parse_perf_output(result.stderr)


def _parse_perf_output(output: str) -> dict:
    """Parse perf stat stderr output into a dict."""
    stats = {}

    for line in output.split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or "Performance counter" in line:
            continue

        # Pattern: "1,234,567      instructions" or "1,234,567      instructions:u"
        match = re.match(r"([\d,\.]+)\s+(\S+)", line)
        if match:
            value_str = match.group(1).replace(",", "")
            name = match.group(2).removesuffix(":u").removesuffix(":k")
            try:
                value = float(value_str)
                stats[name] = value
            except ValueError:
                pass

    return stats


def _ratio(stats: dict[str, float], numerator: str, denominator: str, scale: int = 1) -> float | None:
    top, bottom = stats.get(numerator), stats.get(denominator)
    if top is None or bottom is None or top < 0 or bottom <= 0:
        return None
    if not math.isfinite(top) or not math.isfinite(bottom):
        return None
    ratio = top / bottom * scale
    return ratio if math.isfinite(ratio) else None


def print_analysis(stats: dict[str, float]) -> bool:
    """Print analysis and optimization recommendations."""

    print(f"\n{'=' * 70}")
    print("Hardware Counter Analysis")
    print(f"{'=' * 70}\n")

    ipc = _ratio(stats, "instructions", "cycles")
    l1_miss_rate = _ratio(stats, "L1-dcache-load-misses", "L1-dcache-loads", 100)
    llc_miss_rate = _ratio(stats, "LLC-load-misses", "LLC-loads", 100)
    branch_miss_rate = _ratio(stats, "branch-misses", "branch-instructions", 100)

    print("  IPC:                ", "unavailable" if ipc is None else f"{ipc:.2f}")
    for name, rate in (("L1", l1_miss_rate), ("LLC", llc_miss_rate), ("Branch", branch_miss_rate)):
        print(f"  {name} miss rate:", "unavailable" if rate is None else f"{rate:.1f}%")
    if all(rate is None for rate in (ipc, l1_miss_rate, llc_miss_rate, branch_miss_rate)):
        return False
    print()

    print(f"{'=' * 70}")
    print("Optimization Recommendations")
    print(f"{'=' * 70}\n")

    recommendations = []

    # IPC bands are a heuristic for scalar-heavy or mixed code on Xeon cores. A tight
    # AVX512 FMA loop retires few, wide instructions per cycle by design, so low IPC
    # on such a kernel is not evidence of a memory bound; read it together with the
    # miss rates below before acting.
    high_misses = ((l1_miss_rate is not None and l1_miss_rate > 10)
                   or (llc_miss_rate is not None and llc_miss_rate > 20))
    if ipc is not None and ipc < 1.0 and high_misses:
        recommendations.append(
            ">> Low IPC and high cache misses suggest a possible memory bottleneck.\n"
            "   - Add prefetch instructions (_mm_prefetch with _MM_HINT_T0 or _MM_HINT_T1)\n"
            "   - Reduce cache blocking tile size\n"
            "   - Check for false sharing in OpenMP parallel regions\n"
            "   Reference: references/memory_patterns.yaml"
        )
    elif ipc is not None and 1.0 <= ipc < 2.0:
        recommendations.append(
            ">> IPC 1.0-2.0: moderate for scalar or mixed code.\n"
            "   - Try loop unrolling (#pragma GCC unroll 4)\n"
            "   - Ensure FMA instructions are being generated (_mm512_fmadd_ps)\n"
            "   Reference: references/simd_optimization_patterns.yaml"
        )
    elif ipc is not None and ipc >= 2.0:
        recommendations.append(
            ">> IPC >= 2.0: the core is not stalling on this path.\n"
            "   - Focus on algorithmic improvements rather than micro-optimization"
        )

    if l1_miss_rate is not None and l1_miss_rate > 10:
        recommendations.append(
            f">> L1 miss rate = {l1_miss_rate:.1f}%: High — cache blocking too large.\n"
            "   - Reduce tile size to fit working set in L1 (48KB per core)\n"
            "   - Add L1 prefetch: _mm_prefetch(ptr, _MM_HINT_T0)\n"
            "   Reference: references/memory_patterns.yaml"
        )

    if llc_miss_rate is not None and llc_miss_rate > 20:
        recommendations.append(
            f">> LLC miss rate = {llc_miss_rate:.1f}%: High — working set exceeds L3.\n"
            "   - Add cache blocking to keep working set within L2 budget (1MB, use 50%)\n"
            "   - Consider streaming stores for write-only data\n"
            "   Reference: references/memory_patterns.yaml"
        )

    if branch_miss_rate is not None and branch_miss_rate > 5:
        recommendations.append(
            f">> Branch miss rate = {branch_miss_rate:.1f}%: Consider branchless patterns.\n"
            "   - Use SIMD masking instead of scalar branches\n"
            "   - Use __builtin_expect for predictable branches"
        )

    if not recommendations:
        recommendations.append(
            "No optimization follows from the available counters."
        )

    for rec in recommendations:
        print(f"  {rec}\n")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile CPU kernel with perf stat")
    parser.add_argument("--kernel-package", required=True, help="Kernel package name")
    parser.add_argument("--op", required=True, help="Kernel function path (e.g., my_kernel.forward)")
    workload = parser.add_mutually_exclusive_group(required=True)
    workload.add_argument("--baseline", type=Path, help="Baseline file for getting inputs")
    workload.add_argument("--synthetic", action="store_true", help="Use synthetic bf16 inputs for diagnostics")
    parser.add_argument("--warmup", type=int, default=10, help="Warmup iterations")
    parser.add_argument("--iters", type=int, default=100, help="Profiled iterations")
    args = parser.parse_args()

    print(f"\n{'=' * 70}")
    print("CPU Kernel Profiler")
    print(f"{'=' * 70}")
    print(f"Kernel: {args.op}")
    print(f"Warmup: {args.warmup}, Iters: {args.iters}")

    if not _CFG.get("perf_stat_enabled", True):
        print("\n  perf_stat_enabled=false in config.yaml. Skipping.")
        sys.exit(0)

    if args.synthetic:
        print("Workload: synthetic 1024 x 4096 bf16")
    else:
        args.baseline = args.baseline.resolve()
        if not args.baseline.is_file():
            sys.exit(f"Profiling unavailable. Missing baseline {args.baseline}")
        print(f"Workload: {args.baseline}")
    stats = run_perf_stat(args.kernel_package, args.op, args.warmup, args.iters, args.baseline)
    if not print_analysis(stats):
        sys.exit("Profiling unavailable. No usable counter pairs.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--run-workload"]:
        _run_workload(*sys.argv[2:])
    else:
        main()
