---
name: commit-push-current-branch
description: 'Use when a human explicitly asks to commit and push to the checked-out branch (excluding the default branch) with no branch creation and no pull request. Not for a pull request: use commit-push-pr.'
disable-model-invocation: true
---

# Commit and push current branch

Commit the working tree on the currently checked-out branch and push fast-forward to `origin/<current-branch>` only. Never create or switch branches, open PRs/MRs, link stacks, create merged-PR follow-ups, force-push (`--force` or `--force-with-lease`), or rewrite published history. Route feature-branch creation, PRs, stack publication, or post-merge follow-ups to `commit-push-pr`.

## 1. Inspect tree and prove `origin/<current-branch>` preflight

Run `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, `git remote`, and `git rev-list --left-right --count origin/$(git branch --show-current)...HEAD 2>/dev/null || echo NO_REMOTE_BRANCH`.
- Empty branch (detached HEAD): stop before committing.
- Clean tree + `0` ahead (and not `NO_REMOTE_BRANCH`): stop with zero mutation (routing link-only stack requests to `commit-push-pr`).
- No `origin` remote: skip remote preflight, author commits below, and report local-only.

When `origin` exists, prove all four remote invariants before committing (and re-prove immediately before pushing):
1. `remote.origin.push` (`git config --get-all remote.origin.push`) must be empty; `git remote get-url --all origin` (`FETCH_URL`) and `git remote get-url --all --push origin` (`PUSH_URL`) must each return one identical line (stop on custom refspec, missing/multiple URLs, or triangular divergence).
2. Resolve `<default>` strictly from `git ls-remote --symref origin HEAD` matched against `git ls-remote --symref "$PUSH_URL" HEAD` (never `origin/HEAD` cache or guesses); stop and route to `commit-push-pr` if `<current-branch> == <default>` or unresolved.
3. Classify `<current-branch>` via `git ls-remote --heads origin refs/heads/<current-branch>` and `git ls-remote "$PUSH_URL" refs/heads/<current-branch>` (existing one-SHA match vs empty new branch; any failure stops). Prove `<current-branch>` unprotected on the actual push project and `<host>` parsed from `PUSH_URL` (pinning `--hostname <host>` / `GH_HOST` / `GITLAB_HOST`): on GitHub load `GitHub branch protection` in `references/routine-writes.md`; on GitLab exhaustively paginate `projects/<url-encoded-push-project>/protected_branches` (`per_page=100`) matching exact and `*` wildcard names. Any match, error, 404, or partial page blocks as protected/unknown.
4. Separately bind the PR/MR upstream target from `<push-project>` (`gh repo view <push-slug> --json nameWithOwner,parent` on GitHub; `glab api --hostname <host> projects/<url-encoded-push-project>` `forked_from_project.path_with_namespace` on GitLab; dispute on disagreeing `upstream` remote; stop on lookup failure). Exhaustively paginate all-state PRs/MRs on `<target>` matching exact `head.ref`/`source_branch == <current-branch>` and exact source project == `<push-project>` (null source identity or partial page blocks). If verified `MERGED`/`merged` (not closed-unmerged), stop without committing/pushing, report the merged item, and route follow-ups to `commit-push-pr` (`After a merge` in `references/routine-writes.md`).

## 2. Author atomic commits

If the working tree is dirty, commit directly on `<current-branch>` without `git reset --hard`, branch switches, `git add -A`, or `git add .`:
1. Match repo commit conventions (else recent log, else conventional commits defaulting `fix:` over `feat:` when ambiguous) with imperative outcome subjects.
2. Split by mechanism/contract so every commit builds and passes configured repo typecheck/lint (using `git diff -- <file>` + `git apply --cached` when one file spans two mechanisms).
3. Stage named files (`git add <files>`) and commit via outside-repo message file (`git commit -F <msg> -- <files>`), leaving foreign staged entries untouched and excluding secrets, PII, and AI attribution/trailers. Confirm `git status` and hashes. If no `origin` exists, report local-only commits and stop.

## 3. Verify snapshot, rebind on in-scope drift, and push

Run the proving check on the exact final snapshot (unmasked exit 0 required; stop on failure). Load `references/routine-writes.md`, re-run all four destination/default/protection/merged-target proofs above, and anchor the commit range:
- Existing remote branch: require identical single SHA on `origin` and `PUSH_URL`, `git fetch --no-tags origin refs/heads/<current-branch>:refs/remotes/origin/<current-branch>`, re-confirm tip equality, and list `git log --oneline origin/<current-branch>..HEAD` (halt on non-zero left/behind count).
- New remote branch: prove identical `<default>` SHA on `origin` and `PUSH_URL`, `git fetch --no-tags origin refs/heads/<default>:refs/remotes/origin/<default>`, and list `git log --oneline origin/<default>..HEAD`.

Record actor, host/repo, bound upstream target, URLs, local `HEAD` full OID, remote tip OID (`absent` if new), and commit list. Re-verify immediately before push (rebinding and re-running proofs automatically on in-scope drift of the same branch/destination; halting on scope change, divergence, or failed proof). Push via explicit OID refspec without `-u`:
`git push --no-follow-tags origin <recorded-full-head-SHA>:refs/heads/<current-branch>`
Fetch and `--set-upstream-to=origin/<current-branch>` afterward only if tracking is needed. Verify empty `git status --porcelain` and `0 0` from `git rev-list --left-right --count origin/<current-branch>...HEAD`, then report branch, matched URLs, tip SHA, pushed commits, and verification output.
