---
name: autoplan
description: 'Use when the user runs /autoplan on a plan or idea. Reviews, amends, and derives purpose-named tasks. Standalone runs stop at a final human approval gate; paired runs hand off to autopilot. Not for a decision-complete plan without a task ledger (use plans-thorough), remote work, credentials, publication, deployment, or irreversible changes.'
---

# Autoplan

Turn a plan or idea into an amended plan and an appended purpose-named task ledger, verified by an independent `plans-review` `PASS` on the exact frozen bytes. Reversible local artifacts only; never executes, publishes, or contacts remotes.

## 1. Intake, write reservations, and ledger

Drop `/skill:<name>` hints; `orchestrate`, `continue`, `go`, and `do it now` resume only an active run. Resolve subject from arguments, else a unique session plan doc or named path; print `subject: <what> (<how found>)` first, or stop before any write with `autoplan needs a plan or idea: pass a path or inline text.` Paired runs require explicit plan-then-execute intent (skill names alone grant no execution authority).

- Reserved writes or repo-read-only plan mode: defer repo writes (ledger, TODOs, `.outline/plan-reviews/` sidecar). In reserved-write mode keep amended plan and `PASS` record in chat only; in plan mode write only the session plan file (`<named-path>` or `local://<slug>-plan.md`) ending with one fenced `jsonl` ledger block, and stop at a review-only approval prompt without emitting an executable `Run:` line until writes lift and the sidecar receipt is written and read back.
- Ledger path resolution (once per run): invocation path -> project instruction plan/task dir `autoplan-ledger.jsonl` -> existing repo `autoplan-ledger.jsonl` -> `tasks/autoplan-ledger.jsonl`. Append-only (`{"id", "description", "phase"}`), never overwriting prior entries. Read the ledger live to increment zero-padded IDs monotonically per phase (`CEO-01`, `DES-01`, `DX-01`, `ENG-01`). Never expose coded IDs in human-facing headings, tasks, or TODOs; present semantic purpose names only.

## 2. Four-phase review and offensive/breaking register

Read file subjects in full (reporting line count) and run deterministic baseline checks (linters, schemas, git state). Run `CEO`, `design`, `DX`, and `engineering` phases (inline with `coverage: inline` if subagents fail/lack support). Favor offensive boundary validation, fail-fast invariants, real state-space entropy reduction, and direct atomic in-scope breaking cutovers with zero compatibility shims. Classify decisions: mechanical (settle silently), reversible taste (settle from conventions, surface at close), and changed-premise / out-of-scope break / scope change / disputed choice (halt for human decision before affected work).

## 3. Freeze, independent review, receipt, and handoff

Settle ledger IDs against a fresh ledger scan immediately before freezing (and re-scan before post-plan-mode append; any ID collision invalidates the digest and requires refreeze + fresh review). Compute `artifact_sha256` over the exact frozen bytes (chat snapshot when writes are reserved; identical file and chat bytes otherwise). Any later edit, added requirement, or ledger renumbering invalidates `artifact_sha256` and requires a new freeze and review.

Invoke `plans-review` once per frozen digest (`plans-review` owns the sole isolation/failure retry; never enclose a second retry or re-review a disagreement). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Normalize `<plan_path>` (workspace-root-relative realpath rejecting escapes for files; trimmed exact `local://<name>.md` for host artifacts) and compute `path_sha256 = SHA-256(UTF-8(<plan_path>))`.

- `PASS`: when repo writes are allowed and `SHA-256(bytes(<plan_path>)) == artifact_sha256`, write and read-back validate `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (`schema_version: 1`, `producer: "plan-review"`, `plan_path`, `artifact_sha256`, `verdict: "PASS"`, `blocking: 0`, `major: 0`, `minor: 0`, `criteria_checked: 8`, `findings: []`, `parent-turn`, `host-instructions`, `neutral_conventions`, `reviewed_at`).
- `AMEND` (including minor-only `blocking: 0, major: 0, minor > 0`): never `PASS`; fix every supported finding (or stop if minor disagreement/zero-byte-change blocks), refreeze, and run a fresh review. Stop on repeated unresolved normalized `(severity, location, cause)`.
- `REJECT` or `not run`: stop and report `BLOCKED`.

After genuine `PASS` and validated sidecar read-back (plus any required human plan-approval evidence bound to `artifact_sha256`):
- Standalone: stop and end with one host-specific line: `Run: <host autopilot> Implement the reviewed plan at <quoted plan path> (artifact_sha256: <sha256>, pass_ref: ".outline/plan-reviews/<path_sha256>-<sha256>.json")`.
- Paired: hand off explicit implementation intent (`Implement the reviewed plan at <quoted plan path>`), `artifact_sha256`, `pass_ref`, and required approval evidence directly to `autopilot` with no second routine prompt.
