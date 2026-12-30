---
name: atomic-issues-and-prs
description: 'Use when the user says "atomic PRs" or requests splitting a body of work into atomic issues and pull requests or merge requests, with one concern per unit. Not for single-change pushes or uncommitted local-only commits.'
---

# Atomic issues and PRs

Split requested work into single-concern, independently buildable, independently revertible issues and PRs/MRs. Parse forge, host, actor, target, and ref boundaries once upfront; fail fast on mismatch. Cut over in-scope callers atomically in the same unit as their contract change with zero shims.

Routine publication (verified unprotected feature pushes, PR/MR create/edit, recorded PR/MR evidence uploads, requested same-repo GitHub stack linking, and 1:1 `After a merge` follow-ups) runs under the initial request without a second prompt. Fork creation, new issue filing, `Closes #N` lines, external/private media outside PR evidence, and old-ref removal/rename or predecessor closure require separate approval; held gated effects never block verified PRs/MRs (except a nonexistent fork before stage A). Never merge, enqueue, enable auto-merge, force-push, or target default/protected refs.

## 1. Bind forge, auth, target, and push URL

1. Bind GitHub/GitLab and `<verified-host>` (including self-managed port) from request URL or `git remote -v`; halt on ambiguity/disagreement. Validate `OWNER/REPO` (`^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$`) or whitespace/control-free `GROUP/PROJECT`.
2. Verify host-pinned auth (`gh auth status --hostname <verified-host>` + `gh api --hostname <verified-host> user --jq .login`, or `glab auth status --hostname <host>` without `GITLAB_TOKEN=$CI_JOB_TOKEN`). Halt on auth/actor mismatch.
3. Bind canonical target (`upstream` else `origin`) with host pinned:
   - GitHub (`GH_HOST=<verified-host>`): `gh repo view <slug> --json nameWithOwner,parent` -> `gh repo view <canonical> --json viewerPermission,defaultBranchRef` (`ADMIN`/`MAINTAIN`/`WRITE` = direct, else fork).
   - GitLab (`GITLAB_HOST=<verified-host>`): `glab api --hostname <verified-host> projects/<encoded>` (`forked_from_project.path_with_namespace` else self) -> `glab repo view <canonical> -F json` (Developer+ = direct, else fork).
4. Set explicit push URL (`https://<verified-host>/<canonical-or-fork>`). Prove fork exists (`gh`/`glab repo view`); if absent, run Stage A approval (`repo fork ... --clone=false`), read back, and rebind. Independently verify push project's upstream matches item 3; push only by explicit URL, never remote name.
5. Read `CONTRIBUTING.md`, `.github/` or `.gitlab/` templates, and branch/commit conventions.

## 2. Cut, order, and verify atomic units

Each unit owns one mechanism/contract change (including its proving tests and all in-scope caller cutovers), builds/lints/tests green on its own committed tree, and reverts cleanly. Isolate standalone mechanical sweeps; split-check units >400 non-generated lines or >10 files (adding core-vs-mechanical review notes if inseparable).

- Base & stacking: default to `<default>`; stack (`<parent-branch>` in direct mode) only when B requires A to build/pass. Flatten fork chains onto `<default>` with a prerequisite banner (never claiming native stack membership on forks or GitLab).
- Snapshot starting state before extraction (never re-stage dirty trees). Commit each unit on its parent boundary (named files, message file, zero AI trailers) and verify typecheck/lint/tests on its committed tree, recording full 40-hex OIDs.

## 3. Linkage and plan record

- Route behavior changes to issue + PR/MR (reusing tickets; new issues gated) and mechanical units to PR/MR only. Send `Closes #N` only for 1:1 issues under separate exact-line approval; use `Part of #N`/`Refs #N` for shared tracking issues. Draft template-compliant bodies (`#M`/`!M`, `#N` placeholders, `commit-push-pr` evidence).
- Stage B record: host, forge, actor, bound target, mode, push URL, per-unit base/head/remote-tip full OIDs (`git ls-remote <push-url> refs/heads/<branch>` or `absent`), push-project branch protection proof (`references/routine-writes.md` on GitHub; exhaustive paged `protected_branches` exact + `*` on GitLab; errors/404s block fail-closed), exhaustive paged all-state duplicate/`MERGED` scan by source project + head ref (null source/partial page/conflicting base blocks), ordered units, stack op, media digests/tokens, and separate approvals. Rebind automatically on in-scope SHA/base/reuse drift; prompt only if scope/target/host/gated effects expand.

## 4. Publish in dependency order

Load `references/routine-writes.md`. Create an approved shared tracking issue first (or strip `Part of #N`/`Refs #N` if held). Before intake and sub-steps 1, 2, 4, 6, run the paged all-state merged-race scan: if `MERGED`/`merged` (not closed-unmerged), leave the old branch untouched and follow `After a merge` via `followup/pr-<M>-review` or `followup/mr-<iid>-review` from live base tip for surviving changes (holding dependents for rebind).

Per unit:
1. Bind matching published prefix read-only (verify at step 7), or create unpublished `<branch>` at `<unit-commit>` (verifying single parent == `<base-ref>`, `HEAD`, diff, unit gate, and fresh protection proof).
2. Re-verify `HEAD`, diff, protection, merged-race, and `ls-remote` tip (`absent`/equal/ancestor only; divergence halts without force), then run `git push --no-follow-tags <push-url> <full-head-SHA>:refs/heads/<branch>`.
3. Upload verified separable media (replacing exact tokens) or `--attach` bundled media (stripping unreconciled tokens on read-back so media errors never block PRs/MRs).
4. Scan open PRs/MRs across all bases by source project + head ref: reuse exact match (stripping unapproved `Closes`), halt on conflicting base, else create via `--body-file`/`--description-file` pinned to `<verified-host>` and `<canonical>` (read back before retrying timeouts).
5. File per-unit issue only under separate approval after duplicate scan (else hold issue and continue).
6. Apply separately approved literal `Closes #<real>` via `--body-file`/`--description-file` and confirm on read-back.
7. Read back full PR/MR JSON + `ls-remote`: confirm `OPEN`/`opened`, repos, `isCrossRepository`, base/head refs + full OIDs, and body.

- Native GitHub stacks (requested same-repo direct mode; checked 2026-12-18: `docs.github.com/en/rest/pulls/stacks`): paginate `GET repos/OWNER/REPO/stacks?pull_request=<PR>` and `stacks/N` (0 matches -> `POST .../stacks`; exact prefix -> `POST .../stacks/N/add`; already linked -> done; split -> report unlinked), re-read PRs right before POST, and read back `stacks/N`.
- Predecessor rename/close requires separate approval naming host, repo, refs, OIDs, `Supersedes #<old>`/`!<old>`, and comment (`POST /repos/{owner}/{repo}/branches/{branch}/rename` on GitHub). Early-unit edits rebuild unpublished children locally or add fast-forward repair commits on published children (never rewriting published history).

Return per-unit host, actor, routing, branch, base/head OIDs, push URL, PR/MR & issue URLs (`created`/`reused`), predecessor/held/stack status, and any merged-race follow-up.
