# Autopilot pipeline gates and state machine

Authoritative gate, repair, receipt, and halt specification for `autopilot`. `mode:stack` denotes effective stack mode (`mode:stack` token or plan decomposed into ordered contract layers; native GitHub stack membership alone never enables it).

## State machine and core invariants

`RUN(P) -> CHECK(P)`: on pass `ADVANCE` (`bind -> order -> prove -> subtract -> review -> finish -> report`); on failure `DECIDE(P)` -> `REPAIR(P)` (if supported/authorized and candidate changes, re-run `CHECK(P)`) else `HALT(P)` (stop dispatch, zero-writes hold on active workers, collect state, emit `report`).

- Convergence: key failed states by `(target, base, candidate tree OID or non-Git file-inventory byte digests, normalized unresolved causes)` (never patch ID; missing identity holds lane). Halt as `non-converged` on recurrence (including A-B-A).
- Authority & scope: parent-only hosted writes after loading `references/routine-writes.md` (fast-forward non-default unprotected feature pushes, necessary commits, requested PR/MR create/edit/stack-link, read-back-ordered repair push -> reply -> resolve; never merge, enqueue, auto-merge, or force-push). Missing scope (unrequested write, `mode:local`, read-only, checkpoint) finishes local work and halts full-mode delivery; missing permission (confirmed host denial/protected ref/wrong account) stops only that write while HTTP 429/rate-limit/abuse/bare 403 halts all writes to that host. Commits run only when authorized or required by requested push/PR (mandatory upfront for `mode:stack`). Never loosen a gate without independent proof and human approval.
- Inherited failures (verifiers & cold review): pre-existing only when preflight baseline holds identical failure/finding identity and cause AND the change neither touches nor newly reaches that path.

## Reviewed-plan receipt identity and intake

Normalize `<plan_path>` (workspace-root-relative `realpath` rejecting outside-root/non-regular files, or trimmed `local://<name>.md` via host reader) and compute `path_sha256 = SHA-256(UTF-8(<plan_path>))`. Reviewed-plan execution requires all three before `bind`: (1) `SHA-256(plan bytes) == independently supplied artifact_sha256`, (2) `pass_ref` resolves to exact `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (rejecting legacy digest-only filenames, symlinks, or mismatches) with `schema_version == 1`, `producer == "plan-review"`, matching `plan_path` and `artifact_sha256`, `verdict == "PASS"`, `blocking == 0`, `major == 0`, `minor == 0`, `findings == []`, `criteria_checked == 8`, and valid isolation, and (3) required human plan approvals bound to `artifact_sha256` plus explicit implementation intent (an immediate yes to a single digest-bound execution preview qualifies; review-only preview replies approve only the plan). Unsettled/`requirements-only` artifacts with explicit implementation intent launch `autoplan` first; digest/receipt mismatches halt with zero edits and never silently replan.

## Preflight and per-phase gates

Workspace evidence follows Git metadata (Git base/head/diff/staged/untracked digests vs session-memory byte checkpoint + complete permitted file list with zero side files). Independently, verifier commands come from project manifests/CI when defined (even in non-Git archives), else caller/contract consumer checks on disposable inputs; verify pinned host tool versions and capture pre-change baseline failures.

| Gate | Pass criteria & receipt | Repair arm `A(P)` / Halt |
|---|---|---|
| `bind` | Digest, scope, acceptance checks, Git/byte-checkpoint evidence, pinned host tools, baseline set, reviewed-plan checks (if applicable), and remote/ref/OID bind recorded. | No repair; halt naming missing/mismatched fact. |
| `order` | Unique units scheduled once in earliest prerequisite-satisfied waves with disjoint write ownership (parent owns shared manifests/indexes; repeated identical edges deduplicated). | No repair; cycles, duplicates, or unknown endpoints halt before dispatch. |
| `prove` | Offensive boundary validation + fail-fast interior assertions + atomic in-scope caller cutovers with zero shims. Checks bind confirmed public consumer seams with independent oracles surviving breaking rebuilds (no mock echoes, snapshots, or test-only production shims). Every bound verifier and added/changed test executes on final candidate (red-to-green defect checks, green-to-green preservation checks, isolated-fault guards; full stack boundary path in `mode:stack`). | Diagnose and repair root cause when `DECIDE` permits; halt with diff + verifier output otherwise. |
| `subtract` | Quoted `simplify result` block (`code` `0`, `11`, or `12`) with behavior preserved. | `13` self-reverts regression and halts; `14`/`15` halt for replanning. |
| `review` | Writers stopped; zero critical/high findings in changed/newly reached behavior (neutral in-memory before/after/inventory packet for non-Git jobs; hidden extra files block). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. | Repair supported critical/high findings when `DECIDE` permits (`not run` fires no repair and halts as missing assessment). |
| `finish` | Post-mutation re-run of all affected earlier gates and bound verifiers green; authorized commits created; in-scope hosted writes verified with read-back receipts (push-only ref/SHA, PR URL + push receipt if pushed, PR-only update receipt, feedback push -> reply -> resolve read-backs, or local-only `not pushed`). | No repair on safety/scope/permission refusals; halt with unpushed state. |

In `mode:stack` (local/unlinked layers only), an additive parent merge preserves a child layer's prior review verdict only when `SHA-256(git diff <parent>..<layer>)` (whitespace-preserving) is byte-identical with zero conflict edits, while fresh head checks still run. Native GitHub stacks require verified linear ancestry (`git merge-base --is-ancestor` + zero merges) and halt for owner restack on divergence.

## Halt handoff and terminal report formats

```
HALT at <phase> (gate <gate-name>)
reason:        <measured failure>
repair tried:  <ordered A(P) firings + outcomes | none, not repairable here>
residual:      <remaining findings / verifier output / refusal>
state:         <commits; remote receipts or local-only; dirty tree?>
next:          <single unblocking action>
```

```
autopilot report
mode:          <full | local-only | stack | stack+local-only> [+ headless]
task:          <one line>
plan:          <request items <count> | plan file <path> | autoplan-formed plan <path> | ready plan executed>
host:          <verifiers | pinned tool checks | learned host facts or none>
phases:        bind <✓|HALT> · order <✓|HALT|skipped> · prove <✓|HALT|skipped> · subtract <✓|HALT|skipped> · review <✓|HALT|skipped> · finish <✓|local-only|HALT|skipped> · report ✓
repairs:       <ordered <gate>: <root cause> | not needed>
gates:         <per-gate receipts including quoted simplify result, review counts or not-run isolation, finish receipts>
inherited:     <baseline failures left untouched/unreached | none>
commits:       <sha + subject | uncommitted>
remote:        <applicable receipt | local-only, not pushed | halted for missing scope | host permission denied (<cause>)>
stack:         <per-layer branch/base/SHA/net-patch SHA-256/verdict/checks or native stack linear-ancestry proof | n/a>
next:          <exact human action | none>
outcome:       <shipped | verified-handoff (no merge) | HALT at <phase> (gate <gate-name>)>
```
