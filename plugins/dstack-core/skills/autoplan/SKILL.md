---
name: autoplan
description: 'Use when the user runs /autoplan on a plan or idea. Reviews, amends, and derives purpose-named tasks. Standalone runs stop at a final human approval gate; paired runs hand off to autopilot. Not for a decision-complete plan without a task ledger (use plans-thorough), remote work, credentials, publication, deployment, or irreversible changes.'
---

# Autoplan

Amend a plan or idea and append a purpose-named task ledger, verified by an independent `plans-review` `PASS` on the exact frozen bytes. Local reversible artifacts only; zero execution, publication, or remote calls.

## 1. Intake, write gates, and ledger

Strip `/skill:<name>`; bare resume verbs (`orchestrate`, `continue`, `go`, `do it now`) resume only an active run. Bind subject from args or unique session plan/path and print `subject: <what> (<how found>)` first, else stop with `autoplan needs a plan or idea: pass a path or inline text.` Paired handoff requires explicit plan-then-execute intent.

- Reserved writes / repo-read-only plan mode: defer repo writes (ledger, TODOs, `.outline/plan-reviews/` sidecar). Keep reserved-write output in chat only; in plan mode write only `<named-path>` or `local://<slug>-plan.md` ending with one fenced `jsonl` ledger block, stopping at a review-only prompt without emitting `Run:` until writes lift and the sidecar is written and read back.
- Ledger path (once per run): invocation path -> project plan/task dir `autoplan-ledger.jsonl` -> existing repo `autoplan-ledger.jsonl` -> `tasks/autoplan-ledger.jsonl`. Append-only `{"id", "description", "phase"}` incrementing live monotonic IDs (`CEO-01`, `DES-01`, `DX-01`, `ENG-01`); expose only semantic purpose names in human-facing headings/TODOs.

## 2. Four-phase offensive review

Read file subjects in full (reporting line count) and run baseline linters/schemas/git checks. Run `CEO`, `design`, `DX`, and `engineering` phases (`coverage: inline` fallback). Enforce offensive boundary parsing, fail-fast invariants, state-space entropy reduction, and atomic in-scope breaking cutovers with zero shims. Settle mechanical choices silently, reversible taste from conventions (noted at close), and halt for human picks on changed premises, out-of-scope breaks, scope shifts, or disputes.

## 3. Freeze, `plans-review`, sidecar, and handoff

Re-scan the ledger right before freezing (and before post-plan-mode append; collisions invalidate digest and require refreeze + re-review). Compute `artifact_sha256` over exact frozen bytes; any subsequent edit or renumbering invalidates it.

Call `plans-review` once per frozen digest (never wrapping a second retry or re-reviewing disagreements). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Normalize `<plan_path>` (repo-relative realpath rejecting escapes, or exact `local://<name>.md`) and `path_sha256 = SHA-256(UTF-8(<plan_path>))`:
- `PASS`: once repo writes are permitted and `SHA-256(bytes(<plan_path>)) == artifact_sha256`, write and read-back verify `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (`schema_version: 1`, `producer: "plan-review"`, `plan_path`, `artifact_sha256`, `verdict: "PASS"`, `blocking: 0`, `major: 0`, `minor: 0`, `criteria_checked: 8`, `findings: []`, `parent-turn`, `host-instructions`, `neutral_conventions`, `reviewed_at`).
- `AMEND` (including `minor > 0`): fix supported findings, refreeze, and re-review; halt on minor disputes, zero-byte fixes, or repeated `(severity, location, cause)`.
- `REJECT` or `not run`: stop as `BLOCKED`.

With `PASS` + verified sidecar (+ required human approval bound to `artifact_sha256`):
- Standalone: stop with `Run: <host autopilot> Implement the reviewed plan at <quoted plan path> (artifact_sha256: <sha256>, pass_ref: ".outline/plan-reviews/<path_sha256>-<sha256>.json")`.
- Paired: pass `Implement the reviewed plan at <quoted plan path>`, `artifact_sha256`, `pass_ref`, and approval evidence directly to `autopilot`.
