# Optimize-extremely: lens catalogue

Dispatch each of the five lenses in a fresh worktree-isolated session with zero inherited conversation, author rationale, or sibling results:

```
Agent(
  prompt  = <lens body> + "\n\n---\n\nSCOPE: " + <scope> +
            "\n\nBOUNDARY_DECISIONS: " + <boundary decisions> +
            "\n\nBEHAVIOR_CONTRACT: " + <contract> +
            "\n\nALLOWED_APPROXIMATION: " + <allowed or none> +
            "\n\nWORKLOAD_FINGERPRINT: " + <fingerprint> +
            "\n\nHOT_PATH: " + <symbol> +
            "\n\nCODE:\n" + <source> +
            "\n\nBEFORE (hyperfine median): " + <before_median_ms> + " ms" +
            "\n\nBENCH_CMD: " + <bench_cmd>,
  isolation = "worktree"
)
```

Load topic references inside a worker ONLY when triggered:
- `references/zero-copy-and-allocation.md`: hot path allocates/copies/clones or compares AoS/SoA, hot/cold splits, or buffer reuse.
- `references/concurrency-design.md`: candidate touches threads, shards, locks, queues, lock-free state, false sharing, or structured concurrency.
- `references/simd-vectorization.md`: hot arithmetic loop missed auto-vectorization or proposes SSE2/AVX2/FMA/NEON intrinsics.

Every lens applies ONE concern, runs `hyperfine '<BENCH_CMD>' --warmup 3 --min-runs 10 --export-json after.json` + the repo-native test suite (setting `speedup_ratio: 1.0` if no worthwhile change exists or any test fails), respects `BOUNDARY_DECISIONS` (cutting over `interior` callers atomically while preserving `boundary` contracts unless explicitly authorized), and returns solely:

```json
{
  "lens": "<algo|data|cache|concur|arch>",
  "change_summary": "<one sentence>",
  "before_median": <float ms>,
  "after_median": <float ms>,
  "speedup_ratio": <float>,
  "behavior_self_assessment": "<exact|approximation:<contract>>",
  "test_result": "<passed|failed:<reason>|skipped:<reason>>",
  "readability_cost": <0.0-1.0>,
  "diff_patch": "<unified diff string>"
}
```

## Lens 1: Algorithmic complexity (`algo`)

Reduce asymptotic or empirical work on `HOT_PATH` without changing data layout or concurrency: (1) `O(n^2)` nested scan -> `O(n)` hash/index lookup, (2) batch N+1 queries, (3) hoist loop-invariant precomputation, (4) linear -> binary search on sorted data, (5) memoize overlapping subproblems, (6) fuse multi-pass `O(n)` loops, (7) early-exit/short-circuit. Score `readability_cost` honestly (`0.0` equal/clearer, `0.5` moderate, `1.0` heavy).

## Lens 2: Data structure and layout (`data`)

Reshape memory organization to cut cache misses, pointer chasing, and allocations (load `references/zero-copy-and-allocation.md` when triggered): (1) pointer-chained nodes -> contiguous `Vec`/slice, (2) AoS -> SoA / hot-cold field split, (3) large-to-small field ordering to cut padding, (4) small `HashMap` -> sorted `Vec` or `AHashMap`/SwissTable, (5) bounded heap `Box`/`Arc` -> stack/inline `SmallVec`/`ArrayVec`, (6) 64-B cache-line alignment on contended structs. State layout invariants in `change_summary` whenever `readability_cost > 0.3`.

## Lens 3: Caching and memoization (`cache`)

Eliminate redundant compute or I/O via bounded caches, lazy init, or coalesced fetches: (1) bounded LRU/closed-key memoization on pure hot functions, (2) hoist pure calls before loops, (3) coalesce duplicate DB/HTTP/file reads, (4) `OnceLock`/`functools.cache` lazy init, (5) bounded-TTL cache where staleness is authorized (`"approximation:<key, invalidation, TTL, size cap>"`), (6) idempotent queue dedup. Unbounded caches in long-lived processes are forbidden.

## Lens 4: Concurrency and parallelism (`concur`)

Exploit cores, cut lock contention, or vectorize independent loops (load `references/concurrency-design.md` and/or `references/simd-vectorization.md` when triggered): (1) data-parallel loop fan-out (`rayon`, goroutines, pools), (2) global lock -> sharded locks/channels/atomics, (3) cache-line pad against false sharing, (4) non-blocking async I/O overlap, (5) guarded SIMD intrinsics + scalar fallback, (6) bounded producer-consumer pipelining. Keep `BENCH_CMD`/inputs identical, run race detectors (`-race`, TSan) + stress tests recorded in `test_result`, and score `readability_cost >= 0.3` unless a single `par_iter()` swap.

## Lens 5: Architectural and structural (`arch`)

Flatten local transfers and dispatch strictly inside `SCOPE` (never subsystem-wide redesign): (1) inline `>4`-deep zero-value wrapper chains, (2) monomorphize known-type virtual/`dyn`/boxed hot dispatch, (3) cut internal JSON/proto encode-decode round-trips across in-scope layers, (4) replace busy-wait polling with events/notifications, (5) fail-fast early boundary/guard ordering before expensive work, (6) single-item fused local pipeline pass. State protected structural invariants in `change_summary`.
