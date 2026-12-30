---
name: autopilot
description: 'Use when a request asks for a new or changed outcome at a bounded target, full delivery of a fix, execution of an approved plan, implementation work that needs autoplan planning first, ordered contract layers with mode:stack, or an immediate approval reply to one execution preview. Not for restoring an existing contract alone, advice, plan-only work, watch loops, or maintenance triage.'
---

# Autopilot

Execute one bounded implementation request across six ordered gates (`bind`, `order`, `prove`, `subtract`, `review`, `finish`, plus unconditional `report`). Load `references/pipeline-gates.md` before any write or halt, `references/drift.md` on changed-copy drift, and `references/assumption-failure.md` on broken approved premises.

## 1. Intake and authority

Strip `mode:local`, `mode:stack`, `workflowz`, decision-method tokens, and `/skill:<name>`; bare resume verbs (`orchestrate`, `continue`, `go`, `do it now`) resume only an active run. Print `subject: <what> (<how found>)` first. Imperative intent at a target suffices; bare skill names, paths, quotes, advice, and plan-only asks write nothing. Restoring an existing failing verifier stays in `grill-core` unless `autopilot`, full delivery, or a contract change is requested.

- Unsettled contract + implementation intent: run paired `autoplan` first and execute only its frozen `PASS` bytes (halt with zero edits if `autoplan` blocks).
- Reviewed plan: before any edit, prove `SHA-256(plan bytes) == artifact_sha256`, valid `PASS` sidecar `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (`pass_ref`), and required human approval bound to `artifact_sha256`; mismatch halts at `bind` without silent replanning.
- Preview reply (`approved`, `run it`, `go on`): authorizes only one digest-bound execution preview (review-only replies approve the plan only).
- Hosted writes: `mode:local` (rejects `stack:N`) and empty `git remote` stay local; configured remotes grant zero implicit authority. When publication/hosted repair is requested, load `references/routine-writes.md` for routine fast-forward feature pushes, commits, requested PR/MR writes/stack links, and read-back-ordered push -> reply -> resolve (`After a merge` handles mid-run merges via 1:1 follow-up). Separate `missing scope` (finish local, halt delivery) from `missing permission` (keep local candidate, name cause/owner, continue siblings; 429/rate-limit/abuse/bare 403 halts host writes). Never merge, force-push, or weaken a gate without proof and human approval.

## 2. Six gates

1. `bind`: record digest, scope, acceptance checks, baseline failures, and tools; pick Git digests vs in-memory byte checkpoint (zero side files) independently from project-native manifest/CI verifiers (else disposable contract consumer checks).
2. `order`: schedule DAG waves with disjoint write ownership (shared files owned by one writer/parent; reject cycles/duplicates/unknowns).
3. `prove`: parse at trust boundaries, assert interior invariants fail-fast, and cut over all in-scope callers atomically with zero shims or fallbacks (gating only unmigrated external consumers or data loss). Run discriminating red-to-green defect checks, green-to-green preservation checks, isolated fault guards, and every bound verifier on the final candidate (0 matched/run checks fails).
4. `subtract`: cut indirection against base and emit `simplify result` (`0`/`11`/`12` pass; `13` self-reverts and stops; `14`/`15` halt to replan).
5. `review`: stop writers and verify zero critical/high findings in changed/newly reached paths. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.
6. `finish`: re-run every bound verifier after final edits, commit when authorized/needed for requested push/PR, collect read-back receipts, and emit `DONE` or `BLOCKED` per `references/pipeline-gates.md`.

Inside the gates, enforce measured baselines on hard budgets, disconfirming checks under doubt, YAGNI subtraction, bounded property/state-model checks (`validation-first` on lifecycle/retry flows including TypeScript), pinned official-doc signatures, spec traceability, single-writer subagent proof, and illegal-state types. Cap local repair at one recheck cycle unless configured otherwise; halt on non-convergence.
