---
name: post-merge-cleanup
description: 'Use when a landed merge, release, or completed change leaves loose ends to clean up. Scans for stale TODOs, deprecations, unused flags, and doc gaps. Not for unrelated refactoring.'
disable-model-invocation: true
---

# Post-merge cleanup

Settle bounded post-merge loose ends (stale `TODO`/`FIXME`/`XXX` or `remove after` markers, satisfied deprecations, unreferenced flags, stale docs/changelog) from a landed merge SHA, PR, MR, or release tag: fix small verified items in a worktree and file owned tickets for out-of-budget items after explicit preview approval. Exclude unrelated refactoring.

## 1. Bind landed diff and stack prefix

Confirm canonical root `git rev-parse --show-toplevel` has `.git` and resolve the merge ref onto the tracked trunk by parent/tree ancestry (else halt `blocked: unresolved-merge-ref`). Derive forge from verified URL/remote (never assuming GitHub). On GitLab, read `glab mr view <iid> -F json` (or exhaustive paged `glab mr list -M`), requiring `state: merged` and `merge_commit_sha`/`squash_commit_sha` on trunk (plus distinct train entry and train pipeline ID/SHA when landed via merge train; checked 2026-12-18: https://docs.gitlab.com/api/merge_trains/, https://docs.gitlab.com/ci/pipelines/merge_trains/).

For a native GitHub stack PR or explicit `stack:NUMBER` / `PR Stack N`, read `gh api --hostname github.com repos/OWNER/REPO/stacks/N` (via single-match paged `stacks?pull_request=P` when by PR; checked 2026-12-18: https://docs.github.com/en/pull-requests/reference/stacked-pull-requests, https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue, https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously, https://git-scm.com/docs/git-merge-tree). Count only members verified `merged` with linear `git merge-base --is-ancestor` and zero merge commits (queued/train/synthetic never prove merged; never enqueue/merge/delete refs still backing open children or rewrite stack history). Scan each landed member's direct `base.sha..head.sha` diff without re-filing lower-member items.

## 2. Filter, fix within budget, or file approved tickets

Drop bot commits (`dependabot`, `renovate`, allowlisted bots), denylisted paths (`auth`, `payments`, public API contracts), `<3`-line context items without tickets, and cross-repo references (flagging escalations). Partition survivors against the unified budget (default `<=5` files, `<=100` lines total, dead-code/doc cleanup only with zero behavior change):
- Within budget: apply minimal fix in a named worktree (`cleanup/<merge-sha>`), testing both merge sides with the real project suite (using non-truncating `O_WRONLY` probe + `git apply --check` reverse round-trip patch if filesystem denies writes, and verifying archive refs before worktree removal). Revert immediately (`deferred` + revert SHA) on any test failure, behavior change, or 2 identical failures. Preview exact fields and require human approval before any remote PR/MR creation (and always gate single cleanup PRs touching >10 files; GitLab uses `glab mr create ... --description-file <file> -y`).
- Out of budget or escalated: preview exact ticket fields (merge SHA, path, class, explicit or `auto-assigned` owner) and create the GitHub/GitLab issue only after explicit human approval.

Update `post-merge-state.md` (`completed`, `deferred`, `ticket-created`; prune >14d; halt read-only `blocked: corrupt-state-file` if corrupt) and write `post-merge-cleanup-report.md` (or one clean confirmation line when zero items exist), including native stack prefix/retarget details when applicable.
