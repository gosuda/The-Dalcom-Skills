---
name: commit-push-pr
description: 'Use when asked to commit and push a feature branch, open or update a pull request or merge request, add review evidence to a PR body, or reshape and annotate a pull request for review. Publishes one PR per concern by default: independent PRs that cannot conflict, or a stack when they depend on each other. Not for direct pushes to the checked-out non-default branch without a PR: use commit-push-current-branch.'
---

# Commit, push, and open the pull request

Commit on one feature branch per concern, optionally reshape local history with consent, attach review evidence, push to `origin`, and open or update GitHub PRs (`gh`) or GitLab MRs (`glab`).

## Modes

- `pull-request` (default): split by concern, commit, verify, attach evidence, push, and open or update one PR/MR per concern.
- `no-pull-request`: commit, verify, and push the feature branch; stop after push.
- `description-only`: map risk, pick evidence, and draft title, body, and reviewer order in chat with zero commits or remote writes.
- `description-update`: update an existing open PR/MR body without committing or pushing.
- `review-prep`: annotate and optionally reshape local commits on a named branch with zero remote writes.

Never push to the default or a protected branch, never force-push (`--force` or `--force-with-lease`), and never rewrite published history. Direct pushes to the checked-out non-default branch with no PR belong to `commit-push-current-branch` (user only): stop before committing and name that skill. Issue-per-concern splits belong to `atomic-issues-and-prs`; post-open watching belongs to `watch-and-repair-pr`.

## Split by concern

In `pull-request` mode, publish one PR/MR per concern (one mechanism, fix, or contract change with its tests and docs that passes checks on its base; keep rename/lint/format sweeps separate). Skip splitting when there is one concern, the user asked for a single PR, the work updates an open PR, or a caller handed off one change.

- Stacked: dependent or conflicting concerns; base each branch on the branch below it (on GitLab or forks, report chains as unlinked; on forks, target upstream base, include prerequisite commits, and note the prerequisite PR at the top of the body).
- Independent: all other concerns; base each on `<default>`.

Build splits in a temporary worktree from a tree snapshot (`GIT_INDEX_FILE` temp index + `git write-tree` when dirty) without mutating the user's checkout:
1. Create each concern branch at its base, apply its paths/hunks, commit, and verify on its own tree.
2. Check non-stacked pairs with `git -c core.attributesFile=/dev/null merge-tree --write-tree --merge-base=<base> <tip-A> <tip-B>`; stack conflicting pairs.
3. Verify the merged tips match the starting snapshot minus named intentional exclusions, publish bottom-up, then remove the temporary worktree.

## Workflow

1. Inspect repo, forge, and auth: run `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, `git remote`, and `git ls-remote --symref origin HEAD`. Derive GitHub vs GitLab from the verified URL or remote; stop if ambiguous. Pin the host (`--hostname` / `GH_HOST` / `GITLAB_HOST`) and verify active login (`gh api --hostname <host> user --jq .login` or `glab auth status --hostname <host>`). In push modes, require `git config --get-all remote.origin.push` to be empty and `git remote get-url --all origin` to equal `git remote get-url --all --push origin` (`PUSH_URL`). Resolve `<default>` from `git ls-remote --symref origin HEAD` (fallback `gh repo view --json defaultBranchRef` or `glab repo view -F json`); with no `origin`, commit locally in commit modes and report `local-only`. For pasted PR/MR URLs in description modes, bind host, project, and number/IID from that URL alone.
2. Check existing PR/MR: skip in `review-prep`. Query open items across all pages matching exact source repo and head branch (`gh pr list --head <branch> --state open -R <base-owner>/<repo>` or `glab mr list -R <target> --source-branch <branch> -F json`). Stop on CLI errors or ambiguous fork identity. If the prior item is `MERGED`, draft from its forge record in `description-only`, stop in `description-update` or `no-pull-request`, or follow `After a merge` in `references/routine-writes.md` in `pull-request` mode. Before creating a new PR/MR, paginate closed items to check for a renamed predecessor (same target, source repo, head SHA, and deleted former ref) and link it instead of reopening.
3. Resolve target and base: push always goes to `origin` (require `WRITE`/`MAINTAIN`/`ADMIN` on `origin`; never create a fork here). Target `upstream` when present, else GitHub `parent` when non-null, else `origin` (on GitLab, bind `-R <target>` and `-H <source>` on forks). User-named base or target overrides defaults.
4. Feature branch: in commit/push modes, create a feature branch from detached HEAD or freshly fetched `origin/<default>` (`git checkout -b <branch> <base>`). Stop on dirty-overwrite conflicts or fetch failure; ask before carrying foreign commits ahead of `origin/<default>`.
5. Commit and optional history reshape: stage named files and commit one logical concern per commit (no AI attribution). Record HEAD, merge-base, range, changed paths, and `HEAD^{tree}`. Reshape local history only when requested or materially clearer: require a clean tree, preview the range, sequence, and backup ref (`refs/backup/<branch>-pre-reshape`), wait for explicit human consent, rewrite, and verify `HEAD^{tree}` matches byte-for-byte (restoring the backup ref on mismatch).
6. Verify and list push set: run fresh verification on the exact tree hash; stop on any failure. List `git log --oneline origin/<default>..HEAD` (new branch) or fetched `origin/<branch>..HEAD` (existing branch).
7. Review evidence: load `references/review-evidence.md` when visual or structural artifacts apply:
   - UI/CLI flow over time: recording (`.mp4`/`.webm`/`.gif`) under `## Demo`.
   - Static visual/terminal output: `.png` under `## Screenshots`.
   - Architecture/data/state flow: D2 rendered to `.svg` (never Mermaid or raw `.d2`) under `## Architecture`.
   - Internal/refactor/docs only: concise check summary under `## Validation`.
8. Compose title and body: assess behavior, data/migration, trust boundaries, concurrency/lifecycle, compatibility, and test coverage against exact paths. Draft concise outcome title, purpose, risk map (riskiest first, marking unverified claims), ordered reviewer walkthrough, evidence/validation (`not run` for post-publish checks), and preserved `Fixes`/`Related:` trailers. Stop here in `description-only` or `review-prep`.
9. Record, verify protection, push, and publish: load `references/routine-writes.md`. Verify destination ref on `PUSH_URL` is non-default and unprotected (`GitHub branch protection` in `references/routine-writes.md`, or full paginated GitLab `protected_branches` exact/wildcard check). Record actor, host, push/target projects, base/head OIDs, uploads (name, bytes, SHA-256, token), and verbatim title/body. Exclude private files or unapproved external assessments. Re-verify HEAD, presence, and protection immediately before pushing `git push --no-follow-tags origin <full-head-SHA>:refs/heads/<branch>`, read back the remote ref, then create or update the PR/MR via `--body-file` / `--description-file`, apply any explicitly requested state transition, and link explicitly requested same-repo GitHub native stacks (`repos/<owner>/<repo>/stacks`) after reading back all layers.
10. Read back: confirm remote branch SHA, PR/MR URL, state, base/head refs, rendered body/attachments, and stack membership; report confirmed operations and any blocked step.
