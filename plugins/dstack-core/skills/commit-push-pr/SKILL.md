---
name: commit-push-pr
description: 'Use when asked to commit and push a feature branch, open or update a pull request or merge request, add review evidence to a PR body, or reshape and annotate a pull request for review. Publishes one PR per concern by default: independent PRs that cannot conflict, or a stack when they depend on each other. Not for direct pushes to the checked-out non-default branch without a PR: use commit-push-current-branch.'
---

# Commit, push, and open the pull request

Commit working-tree changes on one feature branch per concern, verify, attach review evidence, fast-forward push to `origin`, and open/update GitHub PRs (`gh`) or GitLab MRs (`glab`). Route direct checked-out branch pushes without a PR to `commit-push-current-branch` (user only), watching to `watch-and-repair-pr`, and issue-per-concern splits to `atomic-issues-and-prs`.

## Modes and boundaries

- Modes: `pull-request` (default: concern split -> commit -> verify -> evidence -> push -> PR/MR + native stack link), `no-pull-request` (commit, verify, push), `description-only` (read-only risk map + title/body draft, including merged items), `description-update` (edit open PR/MR body only; stop on merged), `review-prep` (local commit annotation + preview-consented tree-identical reshape).
- Never push to default/main/protected/unverified refs, force-push, rewrite published history, create forks, or invent remotes. One push per PR/layer. Load `references/routine-writes.md`: in-scope pushes, PR/MR creates/edits, requested draft/ready/label transitions, and native GitHub stack linking run with recorded payloads and read-back (no second prompt; per-file gate on external/private uploads; external assessments require approval).

## Concern split (`pull-request` default)

Stay single-branch for one concern, explicit single-PR requests, an open PR's scope, or single-change upstream handoffs. Otherwise snapshot `HEAD` + working tree via disposable `GIT_INDEX_FILE` (`read-tree`/`add -A`/`write-tree`), build each concern branch in a temporary worktree (independent on `<default>`, dependent stacked bottom-up; fork chains carry prerequisite commits on upstream base + prerequisite note), verify each branch and pairwise `git -c core.attributesFile=/dev/null merge-tree --write-tree --merge-base=<base>`, confirm combined tips match snapshot minus named exclusions, publish bottom-up (rebuilding unpublished children if fallback commits land below), and clean up the temporary worktree.

## 10-step execution

1. Context & auth: inspect `status`, `diff HEAD`, `branch --show-current`, `log --oneline -10`, `remote`, and `ls-remote --symref origin HEAD` (fallback `repo view`; unresolved -> `DEFAULT_BRANCH_UNRESOLVED`; no `origin` -> local-only commit). Pasted description URLs bind host/project/ID with zero git reads; URL-less `description-update` requires a unique current-head PR/MR. Push modes require empty `remote.origin.push`, one identical fetch/push `origin` URL (`PUSH_URL`), and verified host login (`gh api user` / `glab auth status`). Link-only stack layers jump to step 9.
2. Existing PR/MR & predecessors: paginate open PRs/MRs matching exact head branch + source repo/project (errors stop). If verified `MERGED` in `pull-request` mode, run `After a merge` (`references/routine-writes.md`) on a successor branch without touching the old head. Before create, paginate closed items for renamed predecessors (same repo/source, matching `HEAD` SHA, old ref absent via `ls-remote`); link predecessor URL without reopening.
3. Target & base: `upstream` wins, else GitHub `parent` vs `origin` (`--head <owner>:<branch>` on forks; require `WRITE`/`MAINTAIN`/`ADMIN` on `origin`); GitLab binds `-R <target>` and fork `-H <head>`.
4. Branch placement: branch from freshly fetched `<default>` on detached HEAD or dirty `<default>` (asking before carrying foreign `origin/<default>..HEAD` commits; clean `<default>` stops).
5. Commit & reshape: commit via `commit`; record `HEAD`, merge-base, range, `name-status`, `HEAD^{tree}`. Optional reshape requires clean tree, preview consent, `refs/backup/<branch>-pre-reshape`, and identical `HEAD^{tree}` (`tree-mismatch` restores backup and stops).
6. Verify: run checks exiting `0` on exact `HEAD^{tree}` and list unpushed commits.
7. Evidence: match shape (`## Demo` video/gif, `## Screenshots` png, `## Architecture` rendered D2 SVG [never Mermaid/raw `.d2`], or `## Validation`); load `references/review-evidence.md` for media/diagrams.
8. Risk map & body: cover Behavior, Data/migration, Trust boundary, Concurrency/lifecycle, Compatibility (noting intentional breaking cutovers), and path-tied Tests/evidence (`not run` for post-push checks; preserve trailers) in `$BODY_FILE` (`description-only`/`review-prep` stops here).
9. Protect, push, & link: prove `<branch>` non-default and unprotected on `PUSH_URL` (`references/routine-writes.md` on GitHub; full paged `protected_branches` wildcard check on GitLab; fail-closed). Record payloads/digests, recheck zero drift, push `git push --no-follow-tags origin <full-head-sha>:refs/heads/<branch>`, read back remote SHA, upload verified media, and create/edit via `--body-file`/`--description-file`. For same-repo GitHub stacks (checked 2026-12-18): publish bottom-up, re-read all layer PRs (`isCrossRepository == false`, exact refs/OIDs), paginate `GET repos/OWNER/REPO/stacks?pull_request=<PR>` + `stacks/N` (0 matches -> `POST .../stacks`; prefix match -> `POST .../stacks/N/add`; exact match -> done; split -> stop), POST once on zero drift, and read back `stacks/N` (GitLab/forks report `unlinked`).
10. Read-back: confirm clean status + `0 0` ahead-behind (`no-pull-request`) or full PR/MR JSON read-back (open state, title, refs, OIDs, repo IDs, media links, matching body; re-apply edit once if body landed empty). Report partial mid-sequence failures accurately without force-pushing or blind retries.
