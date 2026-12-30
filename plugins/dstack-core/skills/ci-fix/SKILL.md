---
name: ci-fix
description: 'Use when "CI is red", "fix the checks", or "make CI green" on a PR, branch, or default branch (Main CI), one check needs classifying, or a bounded sweep runs. Not for deploys, credentials, or rerun-as-fix. Non-CI bugs: use grill-core.'
---

# CI fix

Diagnose, repair, or sweep failing CI checks on a PR, MR, branch, or default branch (`Main CI`). Modes: `fix` (default), `classify` (read-only diagnosis and plan), and `sweep` (bounded one-repair-per-tick worktree proposal). Never widen workflow `permissions:`, never add `pull_request_target`, and never substitute a rerun for a code fix. Route merge conflicts to `resolve-merge-conflicts` and non-CI bugs to `grill-core`.

## 1. Bind mode, forge, and targets

Derive GitHub (`GH_PAGER=cat gh`) or GitLab (`glab --hostname <HOST>`) from the verified URL or remote; stop on ambiguity or unauthenticated CLI in `fix`/`sweep` (`classify` continues offline and notes missing CLI).
- Unqualified hosted sweep: run `python3 scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open` (`--repo OWNER/REPO` or `--host HOST --project GROUP/PROJECT`) with complete pagination. Keep forks and unpinned contributor heads read-only unless sandboxed without credentials or network.
- Explicit GitHub stack (`stack:N` or stack URL): read `gh api --hostname github.com repos/OWNER/REPO/stacks/N` (or `?pull_request=P`), verify single-repo chain, take workflow policy from trunk `.base.ref`, and inspect open members parent-before-child by pinned `head.sha` (stopping at any closed-unmerged break).
- Queue / train candidates: keep temporary candidate checks (GitHub `merge_group` runs; GitLab `merged_result` or `merge_train` pipelines via `GET projects/:id/merge_trains/merge_requests/:iid`) separate from head checks; never push to temporary integration refs.

## 2. Inspect head-bound evidence

- GitHub PR: `python3 "<path-to-skill>/scripts/inspect_pr_checks.py" --repo "." --pr "<number-or-url>" --json` (fallback: `GH_PAGER=cat gh pr checks` + `gh run view <run-id> --log-failed`).
- GitLab MR: `python3 "<path-to-skill>/scripts/inspect_mr_checks.py" --host <HOST> --project <GROUP/PROJECT> --mr <IID> --json` (read-only; requires `head_pipeline` matching MR head SHA).
- Main CI / branch: `python3 scripts/inspect_branch_ci.py --provider <github|gitlab> [--branch <default>] [--head-sha FULL_HEX_SHA] [--sandboxed] [--trust-head ID:FULL_HEX_SHA] [--include-drafts] --json`.

Exit `0` (`green`) requires passing required checks on the exact pinned head SHA; exit `1` is `failed`/`unavailable`; exit `2` is `running`/`skipped`/`missing`/`unrelated` (do not diagnose incomplete or mismatched runs). Every failing check record requires name, URL, and real log snippet or `log_pending`/`log_unavailable`.

## 3. Execute mode

### Classify (read-only)
Compare failures against the diff and prior CI history, assign exactly one class and owner (`regression` / `configuration` -> change author; `flake/watch` -> test/platform owner; `infrastructure` -> platform/runner owner; `policy/absent-CI` -> repo/CI owner; `human escalation` -> human reviewer), state one concrete next action, and emit a categorized fix plan without editing files.

### Fix
1. Separate root-cause failures from downstream `blocked-by-dependency` symptoms. Determine the smallest deterministic code or config fix (fixing test nondeterminism rather than rerunning). In interactive runs, get written plan approval naming file paths before editing; autonomous runs edit locally within scope.
2. Apply the minimal change set, run local equivalents of every failing check to exit `0`, and stop at `local-fix-ready` unless publication was requested. If the target PR/MR already merged, route hosted requests through `After a merge` in `references/routine-writes.md`.
3. When publication is requested, load `references/routine-writes.md`. Prove `origin` fetch and push URLs match with standard refspecs (`<verified-push-url>`). Fetch the target tip, reuse an eligible `existing_ci_fix_prs`/`mrs` branch or create `ci-fix/<default>-<short-sha>` (Main CI) / `ci-fix/<original-branch>` (feature branch) in an isolated worktree, stage only verified paths (`git add -- <paths>`), commit `fix: resolve CI failure in <job-name>`, verify push-side branch is non-default and unprotected, push `git push <verified-push-url> <pinned-oid>:refs/heads/<repair-branch>`, and confirm via `git ls-remote`.
4. Open or update a PR/MR via `--body-file` / `--description-file` only when explicitly requested (requesting separate approval for any file uploads or draft/label transitions) and read it back. Watch post-push runs (`gh run watch` / `inspect_mr_checks.py` / `inspect_branch_ci.py --head-sha <pinned-oid>`) only when requested; allow `gh run rerun --failed` only for confirmed flakes/infra with explicit approval.

### Sweep
Per tick up to the attempt cap, reproduce one failing check in an isolated worktree at the CI base commit (handing off flakes/infra), apply and verify the minimal fix with no regressions, and return the proposed patch and attempt count without pushing or merging.

## Output

- `classify`: check name, run ID, signal, single class, owner, one-sentence next action, and read-only fix plan.
- `fix`: failing run, root cause, changed paths, local proof, terminal status (`local-fix-ready`, `push-confirmed`, `checks-pass`, `non-passing`, `non-converged`, or `blocked`), and confirmed push/PR/MR receipts.
- `sweep`: `reproduced` (patch proposal + proof + attempts), `non-actionable`, or `blocked`.
