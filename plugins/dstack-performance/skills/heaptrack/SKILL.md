---
name: heaptrack
description: 'Use when tracking heap allocations on Linux with heaptrack: allocation hotspots, peak heap, temporary allocations, leaks, or a diff of two runs via heaptrack_print. Not for heap errors.'
---

# heaptrack

Profile C, C++, and Rust (`#[global_allocator] static A: std::alloc::System = System;`) heap call counts, peak live heap, temporary churn, and leaks with `heaptrack` (1.5.0; local `.zst`/print/SVG files only, delete to roll back; route OOB/UAF memory errors to `sanitizers`, use LeakSanitizer for zero-overhead leak-only checks, and prefer launching under `heaptrack` over unstable `heaptrack -p` ptrace attach).

## Recording, unmerged peak ranking, diffs, and flamegraphs

1. Build with production optimization + debug symbols (`-g` / `RelWithDebInfo` / Cargo `debug = true`) and record a representative workload: `heaptrack -o run1 ./myapp args` (producing `run1.zst`).
2. Extract rankings via `heaptrack_print -f run1.zst -l 1 -n 20` (`MOST CALLS`, `PEAK MEMORY CONSUMERS`, `MOST TEMPORARY ALLOCATIONS`, leaks, and summary totals): pass `-m 0` before quoting per-stack peak consumption (merged backtraces distort peaks), and compare `peak heap memory consumption` across runs rather than `peak RSS` (which includes heaptrack overhead).
3. Map findings to fixes: high call-to-work ratio -> pool/reserve; high temporary share -> hoist loop buffers; leaks -> fix missing frees or isolate verified third-party globals (`--suppressions leaks.supp --print-suppressions 1`).
4. Optional views: diff two runs (`heaptrack_print -f after.zst -d before.zst`, positive = regression, negative = win), emit flamegraphs (`heaptrack_print -f run1.zst -F stacks.folded --flamegraph-cost-type peak` -> `flamegraph.pl --countname bytes stacks.folded > heap.svg`), or export Massif (`-M run1.massif` -> `ms_print`).

Return summary metrics, top peak/count/temporary/leak stacks, run-to-run deltas, and `.zst`/SVG artifact paths.
