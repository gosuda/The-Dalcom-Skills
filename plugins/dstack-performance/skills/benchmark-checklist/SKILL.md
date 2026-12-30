---
name: benchmark-checklist
description: 'Use when vetting a benchmark number, speedup, regression claim, measurement harness, or library or config comparison before reporting or acting on it. Not for editing code to fix a bottleneck or running open-loop service load tests.'
---

# Benchmark checklist

Audit a performance number, before/after PR claim, regression report, or library/config comparison strictly from real local run evidence before trusting or reporting it. Keep product source untouched (adding error/work counters to local harnesses only when authorized and VCS-reversible; never hit production, shared environments, or paid external endpoints; `one-run ballpark` applies only when explicitly requested, never for competing choices, and still requires checks 4 and 7).

## Setup and seven empirical checks

1. Setup: write the exact claim sentence upfront, read the full harness, check host load (`uptime`, `nproc`; interleave sides if contended), build clean release binaries verifying actual runner binary digests/paths/corpus counts/separate caches (separating disabled, cold-fill, and warm runs plus asymmetric setup/decode costs), and calibrate noise before comparing (retaining all failing cells; restoring pre-probe bytes after single-mechanism disposable probes).
2. Answer all seven checks from run evidence:
   - `1. Why not double?` Profile in an untimed run (`top`/`pidstat`, `perf`/`py-spy`/`node --cpu-prof`, `strace -c`, driver saturation) to name the actual limiter.
   - `2. Was it tuned?` Match production release builds, flags, pools, batching, indexes, and cache warmth on every side (tune or withhold winner if one side ran defaults).
   - `3. Did it break limits?` Check bytes/sec vs disk/NIC bandwidth, ops*cost vs cores, and speedup vs Amdahl's law on the touched share.
   - `4. Did it error?` Count errors/non-2xx/timeouts and verify byte/semantic output correctness (not mere exit 0).
   - `5. Does it reproduce?` Run `>=5` alternating warm pairs (`A, B, A, B...`), reporting median + full range + ratios (using rank-sum/harness stats when close; fix noise if stddev `>20%` of median; treat `<1.05x` gains as inconclusive by default; never cherry-pick fastest runs).
   - `6. Does it matter?` Measure end-to-end user-path share alongside microbenchmarks.
   - `7. Did it even happen?` Confirm timed work actually executed and results were consumed (ruling out unawaited promises, unconsumed generators, dead-code elimination, or silent timeouts).

## Independent claim audit and verdict

Audit non-ballpark speedup/regression claims independently: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Do not issue a verdict if `not run`.

Assign one verdict (`faster`, `slower`, `no measurable difference`, `supported`, `one-run ballpark`, or `inconclusive` whenever the limiter is unnamed, a side ran untuned, physical/Amdahl limits broke, checks 4 or 7 failed/went unverified, or contention prevented interleaving), leading with the verdict, primary metric (`median`, `N` alternating runs, `range`, `limiter`), per-check evidence, and two-axis isolation.
