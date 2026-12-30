# Autopilot pipeline gates and state machine

Authoritative gate, repair, receipt, and halt contract for `autopilot` (`mode:stack` = explicit `mode:stack` token or multi-layer contract plan; native GitHub stack membership alone never enables it).

## 1. State machine, convergence, and reviewed-plan intake

`RUN(P) -> CHECK(P)`: pass -> `ADVANCE` (`bind -> order -> prove -> subtract -> review -> finish -> report`); fail -> `DECIDE(P)` -> `REPAIR(P)` (re-run `CHECK(P)` on changed candidate) else `HALT(P)` (stop dispatch, zero-write hold, emit `report`).
- Convergence: key failures by `(target, base, candidate tree OID or non-Git byte-inventory digest, normalized unresolved causes)` (never patch ID; missing identity holds lane); halt `non-converged` on repeats/A-B-A.
- Authority: parent-only routine writes via `references/routine-writes.md` (unprotected fast-forward feature pushes, required commits [upfront in `mode:stack`], requested PR/MR/stack-link writes, read-back-ordered push -> reply -> resolve; zero merge/enqueue/auto-merge/force-push). Separate `missing scope` (finish local, halt full delivery) from `missing permission` (stop refused write only; 429/rate-limit/abuse/bare 403 halts host writes). Baseline failures count as inherited only when preflight holds identical identity+cause AND the diff neither touches nor newly reaches that path.
- Reviewed-plan intake (before `bind`): normalize `<plan_path>` (repo-relative `realpath` rejecting escapes/non-files, or `local://<name>.md`), compute `path_sha256 = SHA-256(UTF-8(<plan_path>))`, and require (1) `SHA-256(plan bytes) == artifact_sha256`, (2) exact `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (`schema_version: 1`, `producer: "plan-review"`, `verdict: "PASS"`, `0/0/0`, `findings: []`, `criteria_checked: 8`, valid isolation), and (3) human plan approval bound to `artifact_sha256` + implementation intent (mismatch halts with zero edits; `requirements-only` + implementation intent runs `autoplan` first).

## 2. Six gates

| Gate | Pass criteria & receipt | Repair `A(P)` / Halt |
|---|---|---|
| `bind` | Digest, scope, checks, Git/in-memory byte checkpoint (zero side files), pinned tools, baseline failures, plan receipt, and remote/ref/OID recorded. | Halt naming missing/mismatched fact. |
| `order` | DAG waves with disjoint write ownership (parent owns shared manifests/indexes; dedupe identical edges). | Halt on cycles, duplicates, or unknown endpoints. |
| `prove` | Offensive boundary parsing, fail-fast interior assertions, atomic in-scope caller cutovers (zero shims), independent public-seam oracles (no mock echoes/snapshots), and all bound/added checks + stack boundaries green on final candidate. | Repair root cause if `DECIDE` permits; else halt with diff + output. |
| `subtract` | Quoted `simplify result` (`code` `0`, `11`, or `12`) preserving behavior. | `13` self-reverts and halts; `14`/`15` halt to replan. |
| `review` | Writers stopped; zero critical/high findings in changed/newly reached paths (hidden extra files block). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. | Repair critical/high if permitted (`not run` halts without repair). |
| `finish` | Affected gates + verifiers re-run green; authorized commits + read-back hosted receipts (`not pushed` if local-only). | Halt on safety/scope/permission refusals with unpushed state. |

Local `mode:stack` additive parent merges preserve a child's review verdict only if whitespace-preserving `SHA-256(git diff <parent>..<layer>)` is unchanged with zero conflict edits (still re-running head checks); native GitHub stacks require `merge-base --is-ancestor` + zero merge commits.

## 3. Halt and terminal report templates

```text
HALT at <phase> (gate <gate-name>)
reason: <measured failure> | repair tried: <ordered A(P) + outcomes | none> | residual: <findings/output/refusal>
state: <commits; remote receipts or local-only; dirty?> | next: <single unblocking action>
```

```text
autopilot report
mode:      <full | local-only | stack | stack+local-only> [+ headless]
task:      <one line>
plan:      <request items <n> | plan file <path> | autoplan-formed plan <path> | ready plan executed>
host:      <verifiers | pinned tools | learned host facts or none>
phases:    bind <✓|HALT> · order <✓|HALT|skipped> · prove <✓|HALT|skipped> · subtract <✓|HALT|skipped> · review <✓|HALT|skipped> · finish <✓|local-only|HALT|skipped> · report ✓
repairs:   <ordered <gate>: <root cause> | not needed>
gates:     <per-gate receipts including quoted simplify result, review counts/isolation, finish receipts>
inherited: <untouched/unreached baseline failures | none>
commits:   <sha + subject | uncommitted>
remote:    <receipt | local-only, not pushed | halted for missing scope | host permission denied (<cause>)>
stack:     <per-layer branch/base/SHA/net-patch SHA-256/verdict/checks or linear-ancestry proof | n/a>
next:      <exact human action | none>
outcome:   <shipped | verified-handoff (no merge) | HALT at <phase> (gate <gate-name>)>
```
