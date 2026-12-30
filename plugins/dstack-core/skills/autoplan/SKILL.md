---
name: autoplan
description: 'Use when the user runs /autoplan on a plan or idea. Reviews, amends, and derives purpose-named tasks. Standalone runs stop at a final human approval gate; paired runs hand off to autopilot. Not for a decision-complete plan without a task ledger (use plans-thorough), remote work, credentials, publication, deployment, or irreversible changes.'
---

# Autoplan

Review and amend a plan or idea across four perspectives, derive purpose-named tasks into `autoplan-ledger.jsonl`, run an independent `plans-review` assessment on the frozen bytes, and stop at human approval (standalone) or hand off to `autopilot` (paired). Performs only reversible local writes and zero execution or remote calls.

## 1. Intake, write reservation, and ledger rules

- Strip `/skill:<name>` hints; `orchestrate`, `continue`, `go`, and `do it now` resume the active run. Resolve subject from free-text path/idea, else unique session plan; print `subject: <what> (<how found>)` as line 1 (or stop with `autoplan needs a plan or idea: pass a path or inline text.`).
- Paired runs require explicit plan-then-execute intent (or an `autopilot` intake launch), never skill names alone.
- Reserved writes & plan mode: if the user reserves writes until approval, keep the amended plan, ledger lines, and `plans-review` PASS record in chat only until approved, then write exact reviewed bytes and verify `SHA-256 == artifact_sha256`. During repo-read-only plan mode, write only the session plan file (`<named-path>` or `local://<slug>-plan.md`) ending with one fenced `jsonl` ledger block, deferring `.outline/plan-reviews/` sidecar and ledger-file appends until plan mode ends.
- Ledger (`autoplan-ledger.jsonl`): resolve path from invocation -> `AGENTS.md`/`CLAUDE.md` plan/task dir -> existing repo `autoplan-ledger.jsonl` -> `tasks/autoplan-ledger.jsonl`. Read existing entries first and append strictly monotonic `{ "id", "description", "phase" }` lines (`CEO-01`, `DES-01`, `DX-01`, `ENG-01` internally; human-facing headings, plans, and TODOs must use plain semantic task descriptions only, never coded IDs).

## 2. Four-phase review and task derivation

Read file subjects in full (reporting line count) and run a baseline check on target-tree linters/schemas/git state. Run `CEO`, `design`, `DX`, and `engineering` review phases (inline with `coverage: inline` if subagents are unavailable). Favor offensive boundary validation, fail-fast invariants, and atomic zero-shim in-scope breaking cutovers; settle mechanical and reversible taste choices from project conventions in the decision register; stop and ask the human on changed-premise decisions, scope changes, or consequential ambiguity. Derive tasks and settle ledger IDs against the live ledger immediately before freezing.

## 3. Freeze, independent `plans-review`, and handoff

Freeze the exact amended plan bytes (including any plan-mode `jsonl` block) and compute `artifact_sha256`. Any later byte change, added requirement, or ledger-ID collision requires re-settling IDs, re-freezing, and a fresh review.

Invoke `plans-review` once on the frozen artifact by dispatching a new read-only reviewer given only the frozen plan, all eight criteria, and cited source paths (`plans-review` owns the single neutral retry on failure or invalid isolation). If the reviewer fails or is unavailable, record `not run` and stop as blocked. Never self-review.

Compute `path_sha256 = SHA-256(UTF-8 realpath-normalized workspace-relative locator, or trimmed local:// ref)` and handle the verdict:
- `PASS`: when writes are allowed outside plan mode and `SHA-256(<plan_path>) == artifact_sha256`, write and read back `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (`schema_version: 1`, `producer: "plan-review"`, `plan_path`, `artifact_sha256`, `verdict: "PASS"`, `blocking/major/minor: 0`, `criteria_checked: 8`, `findings: []`, `parent-turn`, `host-instructions`, `neutral_conventions`, `reviewed_at`).
  - Standalone: stop at human approval ending with one host-spelled offer line (plus any required approval evidence): `Run: <host autopilot> Implement the reviewed plan at <quoted plan path> (artifact_sha256: <sha256>, pass_ref: ".outline/plan-reviews/<path_sha256>-<sha256>.json")`.
  - Paired: after verifying required plan approvals and sidecar read-back, hand off `Implement the reviewed plan at <quoted plan path>` with `artifact_sha256` and `pass_ref` to `autopilot`.
- `AMEND` (including minor-only `AMEND`): fix supported findings, record disproofs for unsupported ones, re-settle ledger IDs, freeze new bytes, and send to a new read-only reviewer (stop on repeated unresolved causes or zero-byte progress).
- `REJECT` or `not run`: stop and report the blocker.
