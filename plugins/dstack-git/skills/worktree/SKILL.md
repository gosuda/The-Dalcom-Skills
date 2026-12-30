---
name: worktree
description: 'Use when work needs an isolated git worktree: new work, an existing ref, a gated feature workspace, a manifest-tracked loop run, or a candidate patch captured without touching the current checkout. Not for plain branches: work in the current checkout.'
---

# Give the work its own isolated checkout

Place isolated work into a harness-visible or repository-managed git worktree (`new-work` default, `isolate-existing-ref`, `feature-gate`, `loop-run`, or `capture-isolated-patch`). Plain single-branch work stays in the current checkout. Never use `git stash` (shared across worktrees), never double-checkout a branch already checked out elsewhere, and perform zero remote mutations.

## Modes and procedures

Confirm `git rev-parse --show-toplevel` has `.git` before creating anything, and compare `git rev-parse --absolute-git-dir` against canonical `--git-common-dir` to detect existing isolation or submodules (`--show-superproject-working-tree`; `feature-gate` stops inside submodules, while already-isolated checkouts work in place).

- `capture-isolated-patch`: verify `repo-path` and `base-ref` (default `HEAD`), run `git -C <repo-path> worktree add --detach <tmp-path> <base-ref>`, execute `command` inside `<tmp-path>` without committing, run `git -C <tmp-path> add -N .` and write `git -C <tmp-path> diff --binary <base-ref>` to a temp patch file (even on non-zero command exit), then `git -C <repo-path> worktree remove --force <tmp-path>` (preserving `<tmp-path>` only if patch extraction fails) and return patch path, exit code, and outputs.
- `new-work` / `isolate-existing-ref`: prefer native harness worktree tools (`EnterWorktree` / `WorktreeCreate`), falling back to `references/git-fallback.md` with semantic branch names. Check out PRs/MRs onto local branches rather than detached `FETCH_HEAD` (fork-safe: detached add + `gh pr checkout <n>`, or `glab mr checkout <iid> [-R GROUP/PROJECT] [--worktree <path>]`).
- `feature-gate`: ensure the worktree directory is in `.gitignore` (uncommitted), verify relative `core.hooksPath` if configured, run optional setup command (stopping on non-zero exit), and run the project baseline test suite (asking whether to proceed or investigate on failures; ask before falling back to in-place work on sandbox/permission errors). Resolve linked-worktree submodules from the local superproject module store without staging gitlink changes.
- `loop-run`: ensure `.loop-worktrees/` is in `.gitignore` and manage `.loop-worktrees/manifest.json` (`{"version":1,"worktrees":[]}`) under exclusive `.loop-worktrees/.manifest.mutex` (30s stale reclaim, atomic tmp+rename writes). Single-segment `runId` creates `git worktree add -b loop/<runId> .loop-worktrees/<runId> <base>` (`rollback`: remove worktree + `git branch -D`); `mark` sets `active|rejected|escalated|merged|stale`; `cleanup` and `reconcile` (`git worktree list --porcelain`) remove matching non-`active` worktrees strictly without `--force`, archiving unique unmerged work before bulk removal.

## Output

For `capture-isolated-patch`: patch path, exit code, and outputs (original checkout untouched). For other modes: worktree path, branch, mode, creation method, plus setup/baseline status (`feature-gate`) or manifest/cleanup rows (`loop-run`).
