---
name: parallel-launch
description: 'Use when work splits into independent sub-tasks or cross-domain research, or decomposes across phased waves (audits, migrations, research sweeps, or scale one context cannot hold), or the user says orchestrate, orchestrate more, fan out, workflowz, workflow DAG, or orchestrate max. Not for durable scope ownership with per-scope review: use partition-scopes-to-subagents.'
---

# Parallel launch

Split independent concerns or large phased workflows across concurrent agents, run each wave with disjoint write ownership, and stitch the checked results into one verified outcome. Every write stays local and reversible inside the named local targets, with prior content or an exact undo recorded before mutation and zero remote, credential, publish, deploy, or irreversible work.

With fewer than two independent concerns, a quick lookup, or a single edit, work inline instead of splitting.

## 1. Check the dispatch gate and scout inline

Before starting any lane, verify the work does not identify, locate, or profile a private person through deanonymization, triangulation, family matching, pretexting, sockpuppet operations, person-to-person targeting timelines, or inferring a real person from a handle, avatar, topic, or filename (public availability is not permission; private person means anyone other than a public official or public figure acting in that role). Refuse any matching person-level lane, explain why, and offer a public-role or aggregate form instead; re-run this check on `continue`, `more`, or `orchestrate` follow-ups.

Gather the request, the acceptance criteria, and this run's evidence ledger. If the run has none, create `.outline/parallel-launch/<run name>.md` in the repository, with a readable run name, before the first dispatch. Never reuse another run's ledger. If the repository is not writable, keep the ledger in session notes and say that a standing width will not survive compaction. Scout inline until the full target list, diff scope, and call sites are named; never spawn workers while scouting.

This step is done when the dispatch gate clears, the run's evidence ledger exists, and every independent concern or phased wave is listed.

## 2. Partition into disjoint batches and waves

A concern earns its own agent only when it shares no mutable target, shared type/API, migration, lockfile, snapshot, or environment singleton with any concurrent lane. Shared files (manifests, configs, indexes) stay with the parent orchestrator only. Place dependent work into ordered waves so later waves consume earlier evidence.

1. Record every batch's named local targets and capture prior content or an exact undo before any mutation.
2. Give every batch a shared context (`# Goal`, `# Constraints`, `# Contract`), a success-threshold circuit breaker, a liveness interval, and a cut rule.
3. Give each agent one self-contained brief (`# Target`, `# Change`, `# Acceptance`) with complete context, the absolute root of its assigned tree, bounded writable paths, and a result file path under that root (never relying on shared memory or pasted blobs). Tell workers to run repository commands and resolve all paths, refs, and baselines from that root, not from their starting directory or the parent checkout. Outside the root, allow only reads of shared inputs listed in the brief by absolute path as read-only. Tell workers to append partial results to their result file as they go. Workers skip repo-wide formatters, linters, and full suites; the parent runs the shared proof pass once after each wave.
4. Before dispatch, refresh inputs changed by earlier waves. Confirm each assigned tree is checked out at the intended revision. Check every path, line range, symbol, command, revision, and premise in the worker's brief and assigned plan sections against that tree. Correct or remove mismatches. Verify that the worker can load each required skill by the name or absolute path in the brief.

Cap each concurrent wave at 3 to 5 lanes unless the request names a width or a standing width is active. Width requests change the cap:

- `orchestrate more`, `workflowz more`, or `more workflowz` doubles the current cap. Count a default wave as 5.
- `orchestrate max`, `max width`, or `workflowz max` sets one worker per disjoint write scope.
- `normal width` restores the default cap.

No cap exceeds the harness concurrent-agent limit or the number of disjoint write scopes; when either bound cuts the cap, state the count. A standing width holds until `normal width`. Record each change in the run's evidence ledger as one `width: <number>` or `width: max` line, and remove the line on `normal width`. After context compaction, restore the width from that ledger only, cut to the current bounds. Announce each width change once, and keep quick lookups inline.

This step is done when every path in the current wave has at most one writer and each brief is self-contained and checked against its tree.

## 3. Dispatch, verify, and integrate

Detect the host fan-out primitive using `references/host-materialization.md` when running a multi-phase workflow DAG, a `workflowz` run, or a request that widens a running wave. Launch the wave concurrently and wait until every lane returns or is probed and cut at its liveness interval. A bare `continue` or `orchestrate` resumes from the evidence ledger and dispatches the next ready wave.

A widening request (`orchestrate more`, `workflowz more`, `more workflowz`) applies at the first point where the host lets the parent dispatch:

- The host returns control while lanes run: re-run the step 1 dispatch gate and the step 2 partition, then add lanes to the running wave up to the new cap. Admit only ready scopes of the current phase that share nothing step 2 forbids with any lane already admitted to this wave, returned lanes included. Added lanes join that wave's liveness interval and proof pass, and the wave ends only when they return too.
- The host runs the wave inside one blocking call: apply the new cap to the next dispatch after the proof pass, and say so.

After each wave finishes, inspect the actual working tree (not only reported paths) for unauthorized edits or file collisions, reject and re-cut any lane that wrote outside its declared target set, keep evidence files from successful lanes even if the wave failed, and run the parent proof pass before starting the next phase.

For final integration, merge non-conflicting results, reconcile overlaps against the request (reporting trade-offs openly rather than picking silently), and have an independent reviewer check coverage, consistency, evidence support, specification compliance, and code quality against the original request and acceptance criteria.

## When something goes wrong

- Unsafe split, hidden dependency, or two workers touching one file: stop before dispatch or stop the wave and repartition serially, returning `blocked` with conflicting targets if unresolvable.
- Missing evidence at liveness interval: probe once; if the probe fails, retry once when scope is sound, or cut the lane, record the cut, and complete inline or return `blocked`.
- Batch falls below its success-threshold circuit breaker: stop the workflow and rediagnose instead of advancing phases.
- Coverage cap drops units: state what was dropped and why before acting on partial evidence.
- Conflicting results or failed review: never claim completion; return `non-converged` with failed criteria, usable partial results, and targeted follow-up.
- Unauthorized or partial mutation: stop dispatching. Copy any partial results from the affected lanes' result files to the run's evidence ledger. Then restore changed local targets from captured prior content or exact undo. Report restoration status.

## What you hand back

One reviewed composition (or per-phase workflow closure report) mapping each concern or phase to its result, contradictions resolved, proof pass outcome, and review passage. On failure, return usable partial results, `blocked` or `non-converged`, the exact gap or error, restoration status, and one targeted follow-up.

## Reach for more only when

| File | Load when |
|---|---|
| `references/host-materialization.md` | Running a phased workflow DAG or `workflowz` wave, or widening a running wave, and selecting Claude Code, oh-my-pi, or generic subagent fan-out |
