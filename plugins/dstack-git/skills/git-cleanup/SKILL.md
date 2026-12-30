---
name: git-cleanup
description: 'Use when the user explicitly invokes branch or worktree cleanup for a repo with accumulated local branches. Don''t use for remote branch deletion or force-push operations.'
disable-model-invocation: true
---

# Git cleanup

Inventory all local branches and worktrees by merge and cleanliness evidence, then delete only local items confirmed command-by-command by the human. Never mutate remotes or force-push; rollback uses `git reflog` (`git branch <name> <sha>`) and `git worktree add`.

## 1. Enumerate and classify

1. Run `git branch -vv` and `git worktree list`. Exclude the current branch, default upstream branch, and repo-configured protected branches as `protected` upfront.
2. Classify remaining branches against their upstream and current branch via `git branch --merged`, `git branch --no-merged`, and `git log <branch> --not <upstream> --oneline`: `merged` (attach merge commit SHA or empty unique-commit log), `unmerged-with-evidence`, or `unanalyzed` (missing upstream or ambiguous comparison; surface reason, never recommend deletion).
3. Classify each worktree via `git -C <path> status --porcelain` as `clean` or `dirty` (refuse deletion for dirty worktrees).

## 2. Confirm per command and execute

Present the complete inventory and exact quoted commands (`git branch -d <name>`, `git worktree remove <path>`) for recommended `merged` / `clean` deletions without executing anything. Require explicit, unbatched human confirmation for each exact command. Execute confirmed commands sequentially; on any git error, record `failed` with the exact error, halt remaining commands without automatic retry, and state the `git reflog` / `git worktree add` recovery path alongside any completed `deleted` results.
