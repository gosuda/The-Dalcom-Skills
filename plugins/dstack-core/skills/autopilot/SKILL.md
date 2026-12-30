---
name: autopilot
description: 'Use when a request asks for a new or changed outcome at a bounded target, full delivery of a fix, execution of an approved plan, implementation work that needs autoplan planning first, ordered contract layers with mode:stack, or an immediate approval reply to one execution preview. Not for restoring an existing contract alone, advice, plan-only work, watch loops, or maintenance triage.'
---

# Autopilot

Take one bounded implementation request or approved reviewed plan from intake to verified close-out through six sequential gates (`bind`, `order`, `prove`, `subtract`, `review`, `finish`, plus unconditional `report`).

## Intake and authority

Strip control tokens (`mode:local`, `mode:stack`, harness `workflowz`) and `/skill:<name>` hints first; print `subject: <what> (<how found>)` as line 1. `orchestrate`, `continue`, `go`, and `do it now` resume only an identified active run. Quotes, bare invocations, advice, and plan-only requests write nothing.

- Unsettled contract: if explicit implementation intent targets an unformed idea, cross-module spec need, or `artifact_readiness: requirements-only` file, launch `autoplan` first and execute only its frozen bytes after all three receipt checks pass; halt with zero edits if `autoplan` stops or fails a check.
- Reviewed-plan execution: before binding or editing, verify all three checks in `references/pipeline-gates.md`: (1) `SHA-256(plan bytes) == expected artifact_sha256`, (2) canonical `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` `pass_ref` validation (`verdict == "PASS"`, `0/0/0` counts, 8 criteria, verified isolation), and (3) required human approvals bound to `artifact_sha256`. Any mismatch halts at `bind` with zero edits and no silent replan.
- Narrow defect restoration: a named failing check, traceback, or adjudicated defect without full-delivery or contract-change intent takes narrow repair; immediate approval of a single digest-bound execution preview executes its stated scope.
- Hosted writes: `mode:local` and empty `git remote` stay strictly local (reject `stack:N` under `mode:local`). Before requested publication or hosted repair, load `references/routine-writes.md`: only the parent sends verified non-default, unprotected feature-branch fast-forward pushes, requested PRs/MRs, and post-read-back replies/resolutions (never merge or force-push; route mid-run merges through `After a merge`; classify unsendable steps as missing scope vs missing permission; halt host writes on 401, bare 403, 429, or abuse). External assessments require explicit approval.

## Six gates in order

Load `references/pipeline-gates.md` before the first write (and `references/drift.md` or `references/assumption-failure.md` when triggered):

1. Bind: record request/plan digest, limits, acceptance checks, workspace evidence (Git base/head/diff/status digests, or in-memory byte checkpoint and permitted file inventory with zero side files in non-Git workspaces), and verifier commands (project-native from manifests/CI when present, else caller/contract checks on disposable inputs), verifying tool pins and baseline preflight failures.
2. Order: place uniquely named units into earliest dependency waves with disjoint file ownership (halt on duplicate names, cycles, or unknown endpoints; shared files serialize under the parent).
3. Prove: reproduce faults or missing behavior with discriminating checks that reject plausible wrong answers (red-to-green for fixes/new behavior, green-to-green for preserved invariants, fault-detecting for new guards) and run all bound verifiers on the final candidate (zero executed checks fails).
4. Subtract: cut needless indirection, verify after each cut, and emit `simplify result` (`code: 0|11|12`, `base`, `cuts`, `verifier`, `inherited`; halt after restoring `13` regression or on `14`/`15`).
5. Review: stop all writers and dispatch a new read-only reviewer given only the candidate (or non-Git in-memory packet), rubric, and cited source paths. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and halt the review gate. Never self-review. Zero critical or high findings may remain in changed or newly reached behavior.
6. Finish: re-run any gate disturbed by a repair (at most one local repair attempt per run unless repeated review was granted), commit only when requested/authorized, execute in-scope routine remote actions with read-back receipts, and emit `DONE` or `BLOCKED` with the `autopilot report` format in `references/pipeline-gates.md`.

Apply matching internal posture checks inside the gates (`breaking`, `constraint`, `contract`, `doubt`, `minimalism`, `offensive`, `proof`, `source`, `spec`, `subagent`, `type` [non-TS], `validation-first` [temporal/lifecycle protocols including TS]), never loosening a gate or check without verifier proof and human approval.
