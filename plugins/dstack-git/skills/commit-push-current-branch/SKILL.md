---
name: commit-push-current-branch
description: 'Use when a human explicitly asks to commit and push to the checked-out branch (excluding the default branch) with no branch creation and no pull request. Not for a pull request: use commit-push-pr.'
disable-model-invocation: true
---

# Push the branch you are standing on

Commit the working tree on the currently checked-out non-default branch and fast-forward push it once to `origin/<current-branch>`. Never create or switch branches, open or edit a PR/MR, link stacks, rewrite published history, or force-push (`--force` or `--force-with-lease`). Route PR, stack, or default-branch work to `commit-push-pr`.

## 1. Inspect checkout and branch

Run `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, `git remote`, and `git rev-list --left-right --count origin/$(git branch --show-current)...HEAD 2>/dev/null || echo NO_REMOTE_BRANCH`.
- Empty branch (detached HEAD): stop before committing; route feature-branch creation to `commit-push-pr`.
- Clean tree with `0` commits ahead (and not `NO_REMOTE_BRANCH`): stop with nothing to push (routing link-only stack requests to `commit-push-pr`).
- No `origin` remote: skip remote preflight, author local commits below, and report `local-only` without inventing a remote.

## 2. Prove non-default, unprotected destination before committing

When `origin` exists, prove all four before authoring commits (stopping before any commit if any check fails or is unverifiable):
1. Unambiguous URL: `git config --get-all remote.origin.push` must be empty, and `git remote get-url --all origin` (`FETCH_URL`) must return one line matching `git remote get-url --all --push origin` (`PUSH_URL`) exactly.
2. Non-default branch: resolve `<default>` exclusively from `git ls-remote --symref origin HEAD` matched against `git ls-remote --symref "$PUSH_URL" HEAD` (never local `origin/HEAD` cache). If `<current-branch> == <default>`, stop and route to `commit-push-pr`.
3. Unprotected push ref: classify `<current-branch>` on `PUSH_URL` via `git ls-remote "$PUSH_URL" refs/heads/<current-branch>` (1 SHA = existing, empty = new). Pin the verified host (`--hostname` / `GH_HOST` / `GITLAB_HOST`) and verify unprotected status on the actual push project (`GitHub branch protection` in `references/routine-writes.md`, or full paginated GitLab `protected_branches` exact and `*` wildcard match).
4. No merged prior PR/MR: bind canonical target upstream separately (`parent.nameWithOwner` on GitHub, `forked_from_project.path_with_namespace` on GitLab, disputing mismatched `upstream` remotes) and exhaustively paginate all-state PRs/MRs matching exact source project and `<current-branch>`. If verified `MERGED`/`merged`, stop and route follow-ups to `commit-push-pr` (`After a merge` in `references/routine-writes.md`).

## 3. Commit, verify, re-prove, and push

1. Author atomic commits on `<current-branch>` (repo or conventional commit style, one mechanism per commit, named-file staging `git add <files>` + `git commit -F <msg-file> -- <files>`, repo typecheck/lint gate when configured, no secrets/PII or AI attribution). Stop here if no `origin` exists.
2. Run fresh verification covering the exact tree snapshot; stop on failure.
3. Load `references/routine-writes.md`. Re-verify `FETCH_URL == PUSH_URL`, active forge actor, non-default `<default>`, push-project branch protection, unmerged upstream PR/MR status, and remote tip state (for existing branches, `git fetch --no-tags origin refs/heads/<current-branch>:refs/remotes/origin/<current-branch>`, `0` remote-ahead commits, and matching `ls-remote` SHAs; for new branches, empty `ls-remote` and fetched `origin/<default>..HEAD` commit list). Rebind and re-verify on in-scope drift; stop on diverged remotes.
4. Push `git push --no-follow-tags origin <full-head-SHA>:refs/heads/<current-branch>` (never `-u` with raw OID; set upstream tracking separately after read-back if needed) and confirm `git status --porcelain` is empty and `git rev-list --left-right --count origin/<current-branch>...HEAD` prints `0 0`.

## Output

Report branch, matched fetch/push URL, pushed commit hashes and subjects, confirmed remote tip SHA, and verification status (or `local-only` / exact stop reason).
