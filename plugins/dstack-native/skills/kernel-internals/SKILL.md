---
name: kernel-internals
description: 'Use when diagnosing scheduler latency, kmalloc vs vmalloc, page cache, meminfo under pressure, or OOM victim choice, or when reading kernel/sched, mm, or fs source.'
---

# Kernel internals

Diagnose Linux scheduler latency, physical/virtual memory allocation failures, VFS/page-cache pressure, SLUB leaks, and OOM-killer selections read-only from `/proc`, `/sys`, `perf`, `dmesg`, and `kernel/sched/`, `mm/`, `fs/` source (assuming mainline 7.4 or LTS 6.18 unless `uname -r` shows otherwise). Mutate zero host files or sysctls.

## Version-pinned measurement and diagnosis

1. `Scheduler` (`uname -r` first): EEVDF replaced CFS starting in Linux 6.6 (completed in 6.12), replacing 5.13+ `/sys/kernel/debug/sched/{latency,min_granularity,wakeup_granularity}_ns` (and `<=5.12` `kernel.sched_*` sysctls) with `base_slice_ns` where positive-lag tasks win by earliest virtual deadline; never recommend removed CFS tunables on `>=6.6`. Measure with `chrt -p <pid>`, `/proc/<pid>/sched`, `/sys/kernel/debug/sched/debug`, and `perf sched record/latency` (using `isolcpus` if RT `rt_rq`/`dl_rq` starves fair `cfs_rq`).
2. `Buddy & kernel allocators`: inspect `/proc/buddyinfo` (power-of-two page orders; 64-bit x86-64/arm64 use `ZONE_NORMAL`) and `/proc/zoneinfo`. Match allocator to constraint: `kmalloc`/`kzalloc(..., GFP_KERNEL)` for physically contiguous `<=KMALLOC_MAX_SIZE` (`GFP_ATOMIC` strictly when non-sleepable), `vmalloc` for large fragmented buffers, `__get_free_pages` for page orders.
3. `VFS, page cache, and meminfo`: read `/proc/meminfo` fields together (`MemAvailable` low + `Cached` high = reclaimable cache; `AnonPages` high + `SwapFree` low = OOM risk; huge `Slab`/`SUnreclaim` -> `/proc/slabinfo` or `KASAN` + `slub_debug=P`; `Dirty` high -> writeback/I/O lag). Separate `/proc/<pid>/fd` leaks from dentry/inode pressure before touching `vm.vfs_cache_pressure`; check `blockdev --getra` for sequential read throughput (never suggest `drop_caches` outside cold benchmarks).
4. `OOM killer`: read `dmesg` / `journalctl -k`; protect critical daemons with negative `oom_score_adj` (`-1000..1000`) and bound noisy services with cgroup `memory.max`.

Re-read live counters whenever claims conflict with the running kernel, and return the mechanism, version-tagged measurements, and specific remediation.
