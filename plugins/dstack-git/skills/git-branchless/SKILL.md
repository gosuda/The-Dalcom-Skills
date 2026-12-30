---
name: git-branchless
description: 'Use when asked for multi-commit stack edits, rebases, fixups, or stacked-PR publishing with branchless git idioms. Not for plain-git workflows in repos without branchless.'
disable-model-invocation: true
---

# Git branchless

Operate commit stacks with `git-branchless` without branch-juggling, `git rebase -i`, `git reset --hard` on committed work, or force-pushes. Check initialization across linked worktrees first:
`test -d "$(git rev-parse --git-common-dir)/branchless" && git config --get branchless.core.mainBranch`
If both pass, emit `git-branchless active: main=<value>`. If either fails, emit `git-branchless not initialized; skill inactive`, mutate nothing, yield to plain git, and suggest `git branchless init` only if asked.

## 1. Operation routing and commands

| Operation | Required branchless path | Forbidden |
|---|---|---|
| Stack edits (reorder/fixup/squash/split) | `git move -s <src> -d <dest> [--fixup]`, `git move -F`, `git reword`, `git split <commit> <files>...` | `git rebase -i` |
| Base sync / post-merge cleanup | `git sync --pull` (or `git move -b 'stack()' -d origin/main`), `git hide -r <merged-tips>`; read skip summary every time | `git pull --rebase` on a stack, ignoring speculative-merge skip summaries |
| Bisect / undo / discard WIP | `git test run --search binary --exec '<cmd>' 'stack()'`, `git undo -i` (per-clone event log only), `git hide -r <tip>` | `git reset --hard <SHA>` on commits, `git branch -D` to wipe |
| Ephemeral work | Detached HEAD until publish (`git reset --soft HEAD~` before commit and `git checkout -b` right before push stay valid) | Premature `git checkout -b` |

Run `git restack` manually only when smartlog shows abandoned (`✕`) subtrees. Load `references/recipes.md` for multi-step stack/bisect workflows and `references/recovery.md` for abandoned/hidden commit recovery, skip diagnosis, `git branchless snapshot`, and `bug-report`. If a version-gated flag is rejected, use the documented fallback and report it without inventing flags.

## 2. Publish gate

Local edits, restacks, and checks authorize zero remote writes. Never publish (`git push` or `git submit`) to `main`, `master`, `release/*`, or `branchless.core.mainBranch` / `origin/HEAD`, even if requested or checked out.

When the initial request explicitly names a feature stack or feature ref to publish, load `references/routine-writes.md`:
1. Bind `<verified-remote>` to its single verified push URL and select provider from the verified remote (never guessing host). Verify every target ref is non-default, unprotected, and new or fast-forward only with zero force or history rewrite; halt and publish nothing on any failed or unknown check.
2. Re-verify tip OIDs and destinations immediately before each write (rebinding in scope on drift without a second prompt if scope and proofs hold; asking on scope expansion). Push bottom-up via `git push --no-follow-tags <verified-remote> <verified-full-oid>:refs/heads/<feature>` (never `git submit`, `--force`, or `--force-with-lease`), confirming each pushed OID before advancing.
3. On GitLab, stop after push read-back unless MR creation was explicitly requested; when requested, check existing MRs and create missing ones bottom-up against recorded preview fields via `glab mr create --source-branch <branch> --target-branch <parent-or-main> --title <title> --description-file <file> -y` (`-H <head-repo> -R <target-repo>` on forks).

Return the executed command sequence and smartlog state, verified publish receipts (or stopped proof failure), or the inert status line.
