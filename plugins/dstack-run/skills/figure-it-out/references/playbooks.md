# Figure it out: 23-playbook contracts

Every done check requires exercising the real user-facing surface—never compilation, worker self-report, or static reading alone.

| Playbook | Required actions | Real-surface done check |
|---|---|---|
| `investigation` | Reproduce/observe; rank hypotheses; run discriminating probes until one survives | Re-run decisive probe confirming cause and ruling out alternatives |
| `bug-fix` | Reproduce; fix broken source invariant offensively (zero symptom wrappers); migrate callers; add boundary invariant check | Original repro passes on real interface; invariant check fails without fix |
| `perf-issue` | Profile/benchmark baseline; optimize measured hot path under identical workload | Re-run benchmark showing target metric win + green correctness checks |
| `hillclimb` | Fix objective + workload; baseline; keep only single-change measured wins until full pass plateaus | Final fixed-workload run reproduces best win + green correctness check |
| `runtime-forensics` | Align logs/debugger/profiler/dumps to failing interval; trace state to faulting op | Replay/reproduce interval citing runtime proof of fault path |
| `trace-forensics` | Order spans/events across boundaries by IDs/timestamps; locate first code-backed divergence | Timeline with concrete IDs/timestamps verified against code or fresh trace |
| `feature` | Parse at boundary, assert invariants fail-fast, cut over in-scope callers atomically with zero shims, add property checks | Exercise every acceptance case through real CLI/TUI/UI/API/lib + green property checks |
| `refactoring` | Preserve external contract; cut state/branch/coupling entropy; migrate in-scope callers; delete dead code/fallbacks/shims | Real entry-point contract checks pass; call-graph/token search shows zero shim residue |
| `prototype` | Name one uncertainty; build smallest runnable probe with real data/interaction | Run/interact with prototype and record observation answering the uncertainty |
| `visual-parity` | Match reference across viewport/state/content/theme, fixing largest visual delta first | Render real UI at every target viewport/state with zero acceptance-relevant mismatch |
| `authoring-a-skill` | Freeze trigger, authority, inputs, procedure, recovery, output, provenance; eliminate dangling refs | Discover via host loader, run representative prompt, reach declared output cleanly |
| `eval` | Fix cases, deterministic checks/rubric, and baseline; inspect individual failures, not just means | Re-run under recorded conditions with reproducible per-case + aggregate evidence |
| `watch-for` (`until`) | Bind process, terminal predicates, health signals, and authority; poll at bounded intervals | Real process reaches terminal predicate, or concrete blocked/failed health state reported |
| `shipping` | Run release preflight, preview remote writes, obtain human approval, publish via repo release tool | Inspect live consumer destination (release/registry/deploy/endpoint) confirming healthy version |
| `autonomous-run` | Bound objective, scope, done predicate, stops; launch native host agent; integrate result | Parent independently exercises integrated product to satisfy done predicate |
| `cloud-task-orchestrator` | Split DAG units with disjoint ownership; run independent native agents; integrate in order | Parent-level acceptance + integration checks pass with all units accounted for |
| `autopilot-full` | Plan -> implement all units -> review/repair -> real-surface verify -> routine writes (`routine-writes.md`; gate releases/deploys) | User-facing interface verified (+ approved shipping destination verified); zero open units |
| `autopilot-stack` | Map layer contracts; build/verify bottom-up; delete old paths; routine-publish if requested | Top-to-bottom + per-layer boundary exercise passes with zero fallback to old path |
| `session-pickup` | Audit worktree, task files, live processes, handoff; rebuild state from evidence; resume first gap | Resumed real interface reconciled against original ask with fresh current proof |
| `pause-safely` | Stop at clean boundary; roll back partial edits; stop/list owned jobs; write resumption handoff | Worktree + processes match recorded state with one executable next command (no false done) |
| `multi-phase-plan` | Order all outcomes into gated phases; advance only past green gates; re-plan discoveries explicitly | Every phase gate reconciled + final cross-phase real-surface check passes |
| `worktree-cleanup` | Audit worktrees for dirty/unmerged work; preview approved deletions; remove via native/git tool | Re-listed worktrees/branches confirm only approved targets removed and zero unmerged loss |
| `opening-a-pr` | Review `base..head` diff, run checks, draft body, push/create unprotected feature PR (`routine-writes.md`) | Live PR URL read back matching base/head, file range, title/body, and visible checks |
