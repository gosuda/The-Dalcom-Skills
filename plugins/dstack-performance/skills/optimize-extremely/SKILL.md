---
name: optimize-extremely
description: 'Use when a named subsystem must be made as fast as possible through a measured-floor campaign. Not for a single bottleneck fix: use optimize. Not for applying work-removing, complexity-neutral changes without a benchmark campaign: use fastopt.'
---

# Optimize extremely

Run a local, reversible measured-floor optimization campaign on a named subsystem (explicit opt-in required for repo-wide scope; single-bottleneck fixes belong to `optimize`, benchmark-free cleanups to `fastopt`). Every write stays inside the tracked target files plus `.outline/optimize/<target>/`; non-wins and unfinished targets revert cleanly, and winning concerns land one per atomic commit. Load `references/lenses.md` before candidate dispatch, `references/state-and-resume.md` for durable logs/resume, `references/tooling.md` for profilers/harnesses, and `references/experiment-mode.md` only when explicitly requested.

## 1. Bind target, baseline, and floor

1. Bind one target, a representative runnable workload (`>=1s` wall clock, or a fixed `small-set` proxy verified to exercise the same hot units and reported as `small-set`), and the repo-native verifier (stop with zero commits if no workload runs). Classify every consumer channel as interior vs boundary (public API, wire/disk format, deployed config, plugin/reflection) and get explicit human decisions before touching any boundary.
2. Pin release-build baseline via `hyperfine --warmup 3 --min-runs 10 '<cmd>'`, recording median, stddev, min, and max (require `stddev < 20%` of median; stop if noisy). Split units into `hot` (`>=5%` self-time or input-scaling call count) and `cold`.
3. In descending hot time share, state each unit's external contract and compute its theoretical floor with a runnable command (bandwidth bytes, op lower bound, unavoidable syscalls/RTTs). Units within `2x` of floor are done; stop if no hot unit has headroom above `2x`.

## 2. Derive replacement, run isolated lenses, and gate behavior

1. Derive replacements directly from contract and floor (contiguous/batched/single-pass layout) and audit the old code branch-by-branch (`essential` folded in vs `residue` cut).
2. Dispatch 5 isolated candidate workers in separate worktrees across `algo`, `data`, `cache`, `concur`, and `arch` (or 1 isolated worker disclosed as `auto-skip` for a single `<50`-line single-concern function), passing only the bound scope, boundary decisions, contract, workload, baseline, lens rubric, and matching topic references (`references/{zero-copy-and-allocation,concurrency-design,simd-vectorization}.md`). Score measured candidates by `speedup_ratio * behavior_safety * (1 - readability_cost * 0.3)` (`behavior_safety`: `1.0` exact, `0.7` authorized/confirmed approximation, `0.0` unsafe).
3. Gate the top candidate by dispatching a new read-only reviewer given only the leader patch, behavior contract, repo-native checks, and cited source paths to test output identity, errors, boundaries, NaNs, and concurrency. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and stop as blocked without discarding the leader or landing any patch. Never self-review.

## 3. Integrate, grade cold paths, and land atomically

1. Apply the gate-cleared winner to the main worktree, re-measure (`>=3` warmups, `>=10` runs), revert if `baseline_median / integrated_median < 1.05`, and pass the repo verifier plus tests for any uncovered essential branches.
2. Grade every cold unit (`fixed` with proof, `at-floor`, or `left` with reason), delete dead old symbols and temporary `agent-*` worktrees/instruments, commit each winning concern atomically with baseline/integrated medians and variance, and append the terminal record to `.outline/optimize/<target>/`.

## Output

Return commit SHAs, target, winning lens, benchmark command, baseline vs integrated medians/variance/speedup, behavior-gate and repo-check verdicts, cold-path dispositions, isolation fields (and any `not run` blocker), and `.outline/optimize/<target>/` log path.
