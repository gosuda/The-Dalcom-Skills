# Autopilot pipeline gates and state machine

Authoritative gate criteria, repair rules, and report formats for `autopilot`. `mode:stack` means effective stack mode from the invocation token or an approved multi-layer plan (never inferred from GitHub stack membership alone).

## State machine and invariants

```
RUN(P) -> CHECK(P): pass -> ADVANCE (bind -> order -> prove -> subtract -> review -> finish -> report)
                    fail -> DECIDE(P): authorized new repair -> REPAIR(P) -> changed ? CHECK(P) : HALT(P)
                                       otherwise -> HALT(P) (stop dispatch, drain workers, emit handoff + report)
```

- Convergence: key failed states by `(target, base, candidate_tree_oid_or_byte_digests, normalized_causes)` (never patch IDs). Halt recurring states (including A-to-B-to-A) as `non-converged`.
- Authority: load `references/routine-writes.md` before hosted writes. Only the parent sends in-scope routine fast-forward pushes (non-default, unprotected), PRs/MRs, and post-read-back replies/resolutions. Classify unperformed remote steps as missing scope (halt full delivery expecting it; never prompt) vs missing permission (keep verified local candidate; halt all host writes on 401, bare 403, 429, or abuse). In `mode:local` or empty `git remote`, make zero remote calls (reject `stack:N`). Commits require plan/invocation commit authority (stacked branches halt at `bind` without it).
- Implementation: inside permitted files, parse untrusted input once at trust boundaries, fail fast on violated interior invariants, and rebuild bloated owned surfaces from consumer contracts with every in-scope caller migrated and zero compatibility shims. Tests use independent oracles at public consumer seams and survive breaking-driven rebuilds (no mock echoes, snapshots, or test-only production shims).
- Inherited failures: pre-existing only when recorded in the preflight baseline with identical ID/cause on a path neither touched nor newly reached by the change.

## Reviewed-plan receipt verification

Canonicalize workspace root and plan file with `realpath` (rejecting paths escaping workspace root; `local://<name>.md` uses exact trimmed reference bytes) to compute `path_sha256 = SHA-256(UTF-8 normalized locator)`. Executing a reviewed plan requires all three checks at `bind` (zero edits and no silent replan on failure):
1. `SHA-256(plan bytes) == expected artifact_sha256` (never self-seeded from the current file).
2. `pass_ref` resolves to exact regular file `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` (legacy digest-only filenames rejected) with `schema_version == 1`, `producer == "plan-review"`, matching `plan_path` and `artifact_sha256`, `verdict == "PASS"`, `blocking/major/minor == 0`, `findings == []`, `criteria_checked == 8`, `parent-turn == "verified"`, and `host-instructions == "excluded"` (or disclosed neutral conventions).
3. Required human approvals bound to `artifact_sha256` plus explicit execution intent.

Unsettled/requirements-only subjects with explicit execution intent launch `autoplan` before `bind` and proceed only when its frozen output satisfies all three checks.

## Per-phase gates

| Gate | Pass criteria and receipt | Repair arm `A(P)` |
|---|---|---|
| `bind` | Digest, limits, acceptance checks, workspace evidence (Git base/head/diff/status digests, or non-Git in-memory byte checkpoint + permitted file list with no side files), verifier commands (project-native when defined, else consumer checks), pinned host tools, and preflight baseline recorded; reviewed-plan checks pass; remote identity bound if hosted. | None (halt naming missing fact/tool) |
| `order` | Unique units placed once in earliest dependency wave with disjoint file ownership and explaining edges (shared files reserved for parent). | None (halt on duplicates, cycles, unknown endpoints) |
| `prove` | Discriminating red-to-green defect/behavior checks, green-to-green preservation checks, and fault-failing guards executed via all bound verifiers on the final candidate (0 executed/matched tests fails); full bottom-up boundary proof in `mode:stack`. | Diagnose and integrate root repair when `DECIDE` permits |
| `subtract` | Quoted `simplify result` shows `code` in `{0, 11, 12}` with behavior preserved. | Self-revert `13` regression then halt; halt on `14`/`15` |
| `review` | Stop writers; dispatch a new read-only reviewer with candidate (or non-Git before/after packet + permitted file inventory), rubric, and source paths only. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and halt as missing assessment. Never self-review. Zero critical/high findings in changed or newly reached paths. | Repair supported critical/high findings when `DECIDE` permits (`not run` fires no repair) |
| `finish` | Post-mutation gates re-run on final tree; commits match commit authority; in-scope remote writes carry read-back receipts (push ref/SHA, PR URL, reply/resolution IDs, or `local-only`). In local/unlinked `mode:stack`, reuse child review after parent merge only if exact `SHA-256(git diff <parent>..<layer>)` is identical with zero conflict edits; diverged native GitHub stacks halt for owner restack without merge-update or force-push. | None (refusals/missing scope halt cleanly) |

## Halt handoff and report formats

On `HALT(P)`, emit before the report:
```
HALT at <phase> (gate <gate-name>)
reason:        <measured failure>
repair tried:  <ordered A(P) outcomes | none>
residual:      <remaining findings / verifier output / refusal>
state:         <commits, remote receipts or local-only status, working-tree dirty?>
next:          <single unblocking action>
```

Always end with:
```
autopilot report
mode:          <full | local-only | stack | stack+local-only> [+ headless]
task:          <one line>
plan:          <request items <count> | plan file <path> | autoplan-formed plan <path> | ready plan executed>
host:          <verifier commands | checked tool versions | host facts learned or none>
phases:        bind <✓|HALT> · order <✓|HALT|skipped> · prove <✓|HALT|skipped> · subtract <✓|HALT|skipped> · review <✓|HALT|skipped> · finish <✓|local-only|HALT|skipped> · report ✓
repairs:       <<gate>: <root cause>; ... | not needed>
gates:         <per-gate pass/fail receipt summary>
inherited:     <baseline failures left untouched | none>
commits:       <sha + subject | uncommitted>
remote:        <push/PR/feedback receipts | local-only, not pushed | halted for missing scope | host permission denied (<cause>)>
stack:         <per-layer branch, base, head SHA, net-patch/ancestry proof, verdict, checks | n/a>
next:          <exact human action | none>
outcome:       <shipped | verified-handoff (no merge) | HALT at <phase> (gate <gate-name>)>
```
