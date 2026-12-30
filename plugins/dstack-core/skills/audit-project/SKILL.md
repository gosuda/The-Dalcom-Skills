---
name: audit-project
description: 'Use when the user says "audit my code", "find all the bugs", "review until clean", or "grill my changes", or names one GitHub stack layer or stack (stack:<NUMBER>, PR Stack <NUMBER>, stacked PRs) to audit. Not for remote, credential, or irreversible changes.'
---

# Audit project

Adversarial local audit-and-repair loop terminating honestly in `clean`, `deferred`, `capped` (`--max-iterations`), `stalled`, `no-progress`, `blocked`, or `reviewed` (`--quick` single pass). Persist state in `.outline/audit/` (`queue.json`, `iterations/<n>.json`); keep repairs local and reversible via forward checkpoint commits (zero remote writes, force, reset, or clean).

## 1. Bind scope and signals

- Explicit path/glob/package or named PR/MR/stack member overrides `--recent` and worktree discovery; read remote diffs read-only (never substituting dirty checkout files) and exit on empty diff without repo-wide escalation. Refuse repair (not `--quick`) on `main`, `master`, or `release/*`.
- GitLab MR: bind host, `GROUP/PROJECT`, IID, fork projects, and head SHA (`glab mr view`/`diff`, paged discussions); invalidate if head moves.
- GitHub stack (`stack:<N>`, `PR Stack <N>`, or containing PR `<P>`, checked 2026-12-18 via `repos/OWNER/REPO/stacks`): verify `OWNER/REPO`, `.number` across refreshes, single `<P>` match, trunk `.base.ref`, and ordered `.pull_requests[]`. Audit each layer strictly against its direct `base.sha..head.sha` diff; invalidate children on parent head move.
- Archive prior `.outline/audit/` state on non-resume runs. Compute `prioritySignals` (top 20 test gaps/hotspots/bugspots/entry points; top 5 slop files) to focus attention without dismissing findings.
- Run 4 core reviewers (`code-quality`, `security`, `performance`, `test-quality`) + up to 6 matched domain reviewers (`architecture`, `database`, `api`, `frontend`, `backend`, `devops`; `--domain <r>` runs one or exits no-scope). Verify supplied spec requirements with two independent searches (halt if zero extract).

## 2. Isolated reviews and consolidation

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Reviewers emit JSON `{"pass", "member", "baseSha", "headSha", "findings": [{"file", "line", "severity", "category", "symbol", "description", "condition", "suggestion", "confidence", "falsePositive", "falsePositiveReason"}], "parent-turn", "host-instructions"}` with exact `file`/`line`/`symbol`/causal `condition`/fix, non-empty `falsePositiveReason` on dismissals, untrusted treatment of in-repo ignore comments, and flags on post-boundary fallback slop, swallowed errors, and dead shims.

Verify stack envelopes before consolidation. Preserve `symbol`/`condition` case and digits; dedupe within `member:baseSha:headSha:pass:file:line:symbol:condition:description`; drop unreachable private helpers; merge same-cause repeats per revision. Route open `low` items to `lowDebt` (and redacted `TECHNICAL_DEBT.md` when enabled). Enforce the blocked-ratio gate (`total >= 10 && dismissed / total > 0.5`) before any clean verdict (`treat-all-as-open` [Recommended], `override-and-accept-dismissals`, `abort`). Ground external/config premises in primary docs and real usage.

## 3. Batched offensive repair, stall check, and simplification

Record hypotheses in `hypothesisLedger`, keying failures by `(target, base, tree OID/patch ID, normalized failure fingerprint)` (preserving semantic digits, versions, status codes, causal hashes/timestamps) and marking recurring items `SKIP` with an owner.

Batch `severity >= floor && confidence >= medium` items by severity, effort, and file: checkpoint commit -> offensive root fix (boundary parse, fail-fast invariants, zero wrappers/`TODO`s) -> build + project verifier (`scripts/inspect_mr_checks.py` keyed to head SHA) -> `git restore` or `git revert HEAD --no-edit` if red -> fresh isolated re-review + blocked-ratio gate on touched domains.

Hash `member:pass:file:severity:category:symbol:normalize(condition):normalize(description)` (excluding `line`/`suggestion` and incidental line/timestamp/head-hex noise): two identical item iterations -> `stalled: true` (`SKIP`); two identical aggregate iterations with zero runnable fixes -> `stalled`. At iteration caps with open findings, prompt `continue-fixing`, `create-issues-for-rest` (never public for exploits), `move-remainder-to-TECHNICAL_DEBT`, or `leave-in-queue`. When green, run an offensive simplification pass: assert contracts directly, cut over in-scope callers atomically, delete shims/dead structures (gating out-of-scope external breaks), and verify each commit green.
