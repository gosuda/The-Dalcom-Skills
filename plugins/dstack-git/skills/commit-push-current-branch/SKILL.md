---
name: commit-push-current-branch
description: 'Use when a human explicitly asks to commit and push to the checked-out branch (excluding the default branch) with no branch creation and no pull request. Not for a pull request: use commit-push-pr.'
disable-model-invocation: true
---

# Commit and push current branch

Commit on the checked-out non-default branch and fast-forward push to `origin/<current-branch>` only. Never create/switch branches, open PRs/MRs, link stacks, create merged follow-ups, force-push, or rewrite published history; route those to `commit-push-pr`.

## 1. Tree and remote preflight

Inspect `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, `git remote`, and `git rev-list --left-right --count origin/$(git branch --show-current)...HEAD 2>/dev/null || echo NO_REMOTE_BRANCH`.
- Detached HEAD: stop before commit.
- Clean tree + `0` ahead (not `NO_REMOTE_BRANCH`): stop with zero writes (route stack-link asks to `commit-push-pr`).
- No `origin`: commit locally below and stop.

With `origin`, prove all four invariants before committing and again right before pushing:
1. Empty `git config --get-all remote.origin.push`, and single identical `FETCH_URL` (`get-url --all origin`) == `PUSH_URL` (`get-url --all --push origin`).
2. `<default>` resolved strictly from matching `git ls-remote --symref origin HEAD` and `git ls-remote --symref "$PUSH_URL" HEAD` (never `origin/HEAD` cache); if `<current-branch> == <default>` or unresolved, stop and route to `commit-push-pr`.
3. Consistent `ls-remote` tip across `origin` and `"$PUSH_URL"` for `refs/heads/<current-branch>` (one SHA or absent), and fail-closed unprotected proof on `<push-project>`/`<host>` parsed from `PUSH_URL` (host-pinned `GitHub branch protection` in `references/routine-writes.md`, or exhaustive paged GitLab `protected_branches` exact + `*` check; any match/404/error/partial page blocks).
4. Bound upstream target (`gh repo view <push-slug> --json nameWithOwner,parent` or `glab api --hostname <host> projects/<encoded>` `forked_from_project.path_with_namespace`; halt on `upstream` remote dispute or error) scanned across all-state paged PRs/MRs for `head == <current-branch>` + `source == <push-project>` (null source/partial page blocks): if `MERGED`/`merged`, stop with zero writes and route follow-ups to `commit-push-pr` (`After a merge`).

## 2. Atomic commits

When dirty, commit directly on `<current-branch>` (never `reset --hard`, branch switch, or `git add -A`/`.`): match repo/conventional commit style (`fix:` over `feat:` when ambiguous), split by mechanism/contract so each commit builds/lints (`git diff` + `git apply --cached` for shared files), and run `git commit -F <outside-msg> -- <named-files>` leaving foreign staged entries untouched and omitting secrets/PII/AI trailers. Stop here if `origin` is absent.

## 3. Verify, rebind, and push

Run proving checks on exact `HEAD` (exit `0` required). Load `references/routine-writes.md`, re-prove items 1..4, and anchor range:
- Existing remote branch: fetch `refs/heads/<current-branch>:refs/remotes/origin/<current-branch>`, confirm equal `origin`/`PUSH_URL` SHA and `0` behind, list `origin/<current-branch>..HEAD`.
- New remote branch: fetch `refs/heads/<default>:refs/remotes/origin/<default>`, confirm equal `origin`/`PUSH_URL` SHA, list `origin/<default>..HEAD`.

Record actor, host/repo, upstream target, URLs, `HEAD` OID, remote tip OID (`absent` if new), and commits. Re-verify right before push (auto-rebinding in-scope drift; halting on scope change, divergence, or failed proof), then push without `-u`:
`git push --no-follow-tags origin <recorded-full-head-SHA>:refs/heads/<current-branch>`
Set tracking afterward only if needed; verify clean `--porcelain` and `0 0` ahead-behind, and report branch, URLs, tip SHA, commits, and check output.
