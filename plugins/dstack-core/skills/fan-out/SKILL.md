---
name: fan-out
description: 'Use when work splits into independent sub-tasks or cross-domain research, decomposes across phased waves (audits, migrations, research sweeps, or scale one context cannot hold), needs coupling-based orchestration across subagents or role panels, or the user says orchestrate, orchestrate more, orchestrate max, fan out, workflowz, more workflowz, or workflow DAG. Not for durable scope ownership with per-scope review: use partition-scopes-to-subagents.'
---

# Fan out

Orchestrate concurrent subagents or phased waves with disjoint write ownership and reconcile verified results into one integrated outcome. Reversible local writes only, capturing prior bytes/undo before mutation; zero remote, credential, paid, or deploy actions.

## 1. Dispatch gate, coupling, and disjoint partitioning

1. Person-targeting gate: before any dispatch (and on `continue`/`more`/`orchestrate`), refuse requests that deanonymize, locate, triangulate, or profile a private person, offering aggregate/public-role analysis instead.
2. Scout inline to name targets, diff scope, and call sites before spawning workers. Classify coupling: `Independent`, `Ordered` (handoff from verified prior artifact), or `Adversarial` (advocate vs critic on identical evidence). Run inline with zero `.outline/fan-out/` ledger only when `Independent` work has `<2` concerns or is a single lookup/edit; otherwise create/resume a fresh `.outline/fan-out/<run-name>.md` ledger before spawning.
3. Keep orchestration depth at 1 (workers never spawn subagents). Separate shared state into per-worker files/keys before serializing; shared files (manifests, configs, indexes, cross-owned API migrations) belong to one parent integrator. Partition waves so concurrent writers share zero files, types/APIs, lockfiles, or environment singletons (isolating `CARGO_TARGET_DIR`/`CARGO_BUILD_BUILD_DIR` and temp/build dirs, and budgeting builders x threads against host CPU/RAM).
4. Verify every worker tree (`git -C <lane> rev-parse --show-toplevel`), paths, symbols, skills, and user-assigned models before dispatch. Give each worker a self-contained brief (`# Target`, `# Change`, `# Acceptance`, absolute tree root, writable paths, result file, allowed tools, done predicate, and instruction to match skill triggers only against its bounded assignment and skip repo-wide suites/formatters).

## 2. Wave execution, integration, and cold review

Use `references/host-materialization.md` for DAG/`workflowz` runs or `orchestrate more`/`max` widening (admitting disjoint ready lanes within host/provider limits). Wait on host lane-return/timeout events. On pause-to-review requests, stop new writes after active atomic operations without tidying/committing partial state.

After each wave, inspect the live working tree for out-of-scope edits or collisions (restoring unauthorized writes only when ownership and unchanged bytes confirm safety), verify all 6 artifact properties (exists, covers input, matches schema, within authority, cites evidence, meets done predicate), assign every unit `accepted` / `superseded` / `rejected` with cited reasons, run the parent integrator migration/registration sweep (cutting over cross-owned callers atomically with zero shims) and full proof pass, and run a cold final integration review before reporting. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.
