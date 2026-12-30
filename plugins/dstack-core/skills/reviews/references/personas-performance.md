# Performance lens

Skip on docs/config-only diffs. State the realistic input/load scale for every finding and cite `path:line` (`personas-_contract.md`).

Hunt:
1. Super-linear loops or N+1 query/RPC amplification over load-scaled inputs.
2. Per-iteration heap allocations, avoidable copies, or pointer-chasing in hot loops.
3. Redundant recomputation inside loops or hot call paths.
4. Blocking I/O or CPU stalls on async event loops or critical latency paths.
5. Unbounded caches, maps, or queues without eviction or backpressure (P1 under expected load; unmeasured micro-tuning is P3).
