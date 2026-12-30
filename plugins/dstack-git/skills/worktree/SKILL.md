---
name: worktree
description: 'Use when work needs an isolated git worktree: new work, an existing ref, a gated feature workspace, a manifest-tracked loop run, or a candidate patch captured without touching the current checkout. Not for plain branches: work in the current checkout.'
---

# Worktree

Place isolated local git checkouts where the harness can track them without shared-checkout clobbering or `git stash` (`refs/stash` is shared across worktrees; https://git-scm.com/docs/git-worktree#_refs, checked 2026-12-14). Give concurrent writers disjoint worktrees/files rather than locks, using exclusive lockfiles only for true shared invariants like `.loop-worktrees/manifest.json`. Local-only: zero commits/pushes/PRs (`commit`, `commit-push-pr`, `watch-and-repair-pr` own those) and zero `--force` removals in `loop-run`.

## 1. Five modes and isolation preflight

Select one mode: `new-work` (default), `isolate-existing-ref` (PR/MR head, branch, or commit), `feature-gate` (setup + baseline suite), `loop-run` (`runId`, `pattern`, status `active|rejected|escalated|merged|stale`, cleanup CSV/cutoff), or `capture-isolated-patch` (`command`, optional `base-ref`=`HEAD`, `repo-path`=cwd).

Always verify canonical `<repo-path>` equals `git -C <repo-path> rev-parse --show-toplevel` with `.git` present so `git` never acts on an ancestor:
- `capture-isolated-patch`: verify `--is-inside-work-tree` and `--verify <base-ref>`, run `git -C <repo-path> worktree add --detach <tmp-path> <base-ref>`, execute `command` inside `<tmp-path>` without committing, run `git -C <tmp-path> add -N .` + `git -C <tmp-path> diff --binary <base-ref>` to a temp patch file (even on non-zero exit), `worktree remove --force <tmp-path>` on extraction success (preserving `<tmp-path>` on failure), and return patch path, exit code, and outputs with the original checkout untouched.
- Other modes: compare `git rev-parse --absolute-git-dir` vs canonical `--git-common-dir`. If different, check `--show-superproject-working-tree` (non-empty submodule stops `feature-gate`; empty means already isolated -> work in place or checkout `<ref>`, never nesting worktrees or double-checking out a branch).

## 2. Placement, feature gating, loop manifest, and comparison hygiene

- Placement: prefer native harness worktree primitives (`EnterWorktree`, `WorktreeCreate`, `/worktree`, `--worktree`), else `references/git-fallback.md` from repo root with descriptive branch names. Check out PRs/MRs on local branches (never detached `FETCH_HEAD`): create detached then fork-safe `gh pr checkout <n>` or host-verified `glab mr checkout <iid> [-b <branch>] [-R GROUP/PROJECT]` (manual fallback `git fetch <source-remote> merge-requests/<iid>/head:mr-<iid>`). In `feature-gate`, fall back in-place on non-permission creation failure, or ask via blocking question tool on sandbox/permission failure.
- `feature-gate`: ensure worktree path is in `.gitignore` (uncommitted), verify relative `core.hooksPath` exists in the worktree (common-dir hooks already run without copying; verify local submodule store + pinned gitlink without staging gitlink edits), run optional setup command (stopping on non-zero), and run baseline suite (asking proceed vs investigate on failure before claiming green).
- `loop-run`: under `.loop-worktrees/` (added to `.gitignore`), guard `.loop-worktrees/manifest.json` (`{"version":1,"worktrees":[]}`; halt on foreign shape) with exclusive `.manifest.mutex` (30s stale reclaim, 30s retry, tmp+rename writes). `create` requires single-segment non-`active` `runId` (`git worktree add -b loop/<runId> .loop-worktrees/<runId> <base>`, rolling back worktree + branch on manifest write error); `mark` updates status; `cleanup` removes non-`active` matching entries without `--force`; `reconcile` diffs `git worktree list --porcelain` against manifest (removing orphans only when explicitly instructed, never `--force`).
- Comparison and bulk-cleanup proofs: keep build/runtime scratch separate across compared checkouts, bind exact paths/OIDs/dirty overlays/build-system artifact correspondence (verifying both merge parents on merge proofs), and archive unique commits/dirty edits in a verified ref or bundle before bulk removal.

Return capture patch/outputs or worktree path, branch, mode, method, feature-gate setup/baseline results, and loop-manifest rows.
