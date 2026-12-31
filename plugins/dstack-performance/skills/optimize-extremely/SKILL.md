---
name: optimize-extremely
description: 'Use when a named subsystem must be made as fast as possible through a measured-floor campaign. Not for a single bottleneck fix: use optimize. Not for applying work-removing, complexity-neutral changes without a benchmark campaign: use fastopt.'
---

# Optimize extremely

Execute a measured-floor optimization campaign over an explicitly named subsystem (never escalating to repo-wide without opt-in; route single bottleneck fixes to `optimize` and unmeasured complexity-neutral work cuts to `fastopt`). Rebuild hot units from contract and physical floor, prove `>=1.05x` integrated speedup past adversarial behavior gates, grade every cold unit, and land one winning concern per atomic commit (reverting non-wins and deleting old structures/residue; zero half-rebuilt state, zero remote/paid/credential writes). Track append-only run state under `.outline/optimize/<target>/` (`references/state-and-resume.md`, `references/tooling.md`, `references/lenses.md`, plus `references/experiment-mode.md` only when broad parameter/config search is explicitly requested).

## 1. Bound scope, classify boundaries, pin `<20%` baseline, and price floors

1. Bind exact tracked target files + `.outline/optimize/<target>/`, runnable `>=1s` representative workload (`small-set` labeled + 2-size call-count scaling check when scaled down, running full workload once on integrated winner when feasible; halt with zero commits if no workload exists), repo-native verifier, and optional user limits.
2. Classify every consumer channel: `interior` (all callers in-tree, nothing persisted/shipped -> direct atomic breaking cutovers with full caller migration need no human prompt while preserving required behavior) vs `boundary` (external API, wire/disk format, deployed config, reflection/plugin seam -> require explicit user decision before any candidate worktree touches it).
3. Pin release baseline via `hyperfine --warmup 3 --min-runs 10 '<cmd>'`, requiring `stddev < 20%` of median (halt noisy otherwise). Partition units into `hot` (`>=5%` self-time/plateau or input-scaling call count) and `cold` (halt if zero hot units).
4. Price each hot unit in descending share from its external caller/test contract (never its old internals), computing command-verified physical/algorithmic/syscall floor and `headroom = measured / floor` (`<=2x` is at-floor). Re-derive replacements from contract + floor (contiguity, SoA/hot-cold split, single-pass batching) and audit every old branch as `essential` (folded in) or `residue` (deleted).

## 2. Five-lens isolated fan-out, cold behavior gate, cold grading, and atomic commit

1. Dispatch 5 isolated worktree workers (`algo`, `data`, `cache`, `concur`, `arch` per `references/lenses.md`, attaching `references/{zero-copy-and-allocation,concurrency-design,simd-vectorization}.md` only when load conditions match; or 1 `auto-skip` isolated worker for a single `<50`-line single-concern function), appending durable candidate records and scoring `speedup_ratio * behavior_safety * (1 - readability_cost * 0.3)` (`1.0` exact, `0.7` authorized+confirmed approximation, `0.0` unsafe).
2. Gate the top candidate's behavior independently across contracts, errors, boundaries, empty/negative/NaN inputs, and concurrency: For each independent review pass, dispatch a new read-only reviewer with only the artifact, rubric, and source paths (no author rationale or prior verdicts); never fork or resume, never self-review, and record `not run` if unavailable or failed after one retry. If the gate ends `not run`, halt `blocked` without discarding the leader or landing any patch; on gate failure, discard and test the next candidate.
3. Apply the gate-cleared winner to main worktree, re-measure (`--warmup 3 --min-runs 10`), revert if `baseline_median / integrated_median < 1.05` or repo verifier fails, grade every cold unit (`fixed` with proof, `at-floor`, or `left` with reason), delete superseded code/symbols, land one concern per atomic commit, clean `agent-*` worktrees, and append terminal `done` status (`exit 0` only when full contract + cold grades complete).

Return commit SHAs, target, lens, benchmark command, baseline/integrated medians+variance+speedup, behavior-gate + cold-unit verdicts, two-axis isolation (and any `not run` blocker), and `.outline/optimize/<target>/` log path.
