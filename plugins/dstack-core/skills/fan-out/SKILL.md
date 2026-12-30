---
name: fan-out
description: 'Use when work splits into independent sub-tasks or cross-domain research, decomposes across phased waves (audits, migrations, research sweeps, or scale one context cannot hold), needs coupling-based orchestration across subagents or role panels, or the user says orchestrate, orchestrate more, orchestrate max, fan out, workflowz, more workflowz, or workflow DAG. Not for durable scope ownership with per-scope review: use partition-scopes-to-subagents.'
---

# Fan out

Split independent tasks or phased waves across concurrent subagents with disjoint write ownership, verify artifacts, and integrate into one checked outcome. All writes stay local and reversible with pre-mutation undo state recorded; zero remote, credential, publish, or deploy actions.

## 1. Safety gate, scouting, and coupling

1. Refuse any lane that identifies, locates, deanonymizes, or profiles a private person (anyone outside a public official/figure acting in that role), offering an aggregate or public-role alternative; re-check on `continue`/`more`/`orchestrate`.
2. Scout inline to map the target list, diff scope, and call sites before spawning workers.
3. Classify coupling (`independent`, `ordered`, `adversarial`). If work is `independent` with `<2` concerns, a quick lookup, or a single edit, execute inline without creating `.outline/fan-out/` state. Otherwise create or resume `.outline/fan-out/<run-name>.md` and select the dispatch pattern:
   - Mergeable independent tasks or multi-unit roles: spawn 1 subagent per task/unit in the same turn with a fixed output path/schema, then verify and reconcile.
   - Large-input digests: pass each worker only its slice and digest schema, keeping raw text out of orchestrator context.
   - Ordered tasks: spawn 1 ready task, verify its artifact, extract exact next input, then spawn the dependent task.
   - Adversarial role panel: spawn advocate and critic from identical evidence in one turn (or sequentially without cross-sharing if concurrency-capped) and adjudicate claim-evidence-objection records against cited sources.

## 2. Disjoint waves and tree protection

- Keep orchestration depth at 1: workers never spawn subagents and match skill triggers strictly to their bounded assignment.
- Partition concurrent waves so no two concurrent writers share a file, type/API contract, migration, lockfile, or runtime singleton; shared manifests/indexes/registrations belong exclusively to the parent integrator after writers freeze.
- Capture pre-mutation hashes/before-images, verify each checkout root via `git -C <lane> rev-parse --show-toplevel`, isolate build/temp dirs (`CARGO_TARGET_DIR`, `CARGO_BUILD_BUILD_DIR`), and budget compiler/test threads safely.
- Give each worker a self-contained brief (`# Target`, `# Change`, `# Acceptance`), absolute root, bounded writable paths, and result file; workers skip repo-wide linters/suites so the parent runs one combined proof pass per wave.
- For DAG/`workflowz` runs or widening (`orchestrate more|max`, `workflowz more|max`), detect host capabilities via `references/host-materialization.md` and admit ready disjoint scopes within host, caller `width:<n>`, and provider limits. If an assignment pauses for read-only review, freeze active writers cleanly without formatting/committing partial state.

## 3. Verify, synthesize, and review integration

After each wave, inspect the actual working tree (undoing and re-cutting any out-of-scope edits without clobbering concurrent work), verify every artifact exists, covers its input, matches schema/authority, cites evidence, and meets its done predicate, and assign each verified unit `accepted`, `superseded`, or `rejected` with reasons before writing the reconciled synthesis.

For final integration, dispatch a new read-only reviewer given only the composed result, original request and acceptance criteria, and cited source paths to check coverage, consistency, spec compliance, and code quality. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and block only the dependent verdict. Never self-review.

## Output

Return the reconciled composition (or per-phase closure report), resolved contradictions, parent proof results, and integration review verdict (or `blocked` / `non-converged` with usable partial artifacts, restoration status, and next action).
