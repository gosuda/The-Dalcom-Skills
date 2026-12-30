---
name: resolve-merge-conflicts
description: 'Use when a merge, rebase, cherry-pick, or stash pop stops on conflicts, or when open PR/MR merge conflicts need parallel discovery and repair in a repository or explicit scope. Not for people-mediation conflicts.'
---

# Finish a stopped integration first, then sweep hosted PR/MR conflicts

Resolve tracked-file text conflicts by preserving compatible intents from both sides, choosing explicitly on genuine contract clashes, regenerating derived files, and proving scoped checks green.

## 1. Two paths and strict boundaries

Verify canonical root (`git rev-parse --show-toplevel` + `.git`) and inspect `git status` + `git diff --name-only --diff-filter=U` (or structured porcelain across worktrees when requested, never hijacking live workers).
- Local stopped-operation path (active unmerged paths with no named hosted target, or `local-only`): reversible local resolution, generator/lockfile rebuild, scoped checks, and completing the active operation (`commit`, `git rebase --continue`, `git cherry-pick --continue`, or `git stash drop` after commit; rollback via `--abort` or `git checkout -m`, never offering `git reset --hard`, and zero remote pushes). Zero unmerged paths on `local-only` returns `trigger-not-met` (noting behind count if behind base).
- Hosted open-PR/MR sweep (named PR/MR URL, stack/filter, or default all-open sweep via `python3 scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open` with full pagination): select only host-reported conflicting open targets (`CONFLICTING`/`DIRTY` or `conflict`/`has_conflicts`, keeping drafts untouched, routing mid-run/intake `MERGED` items to `After a merge` in `references/routine-writes.md`, and excluding untrusted forks/unpinned contributor heads into read-only `skipped_untrusted_heads` unless `--trust-head ID:FULL_HEX_SHA` or credential-free, network-denied `--sandboxed` + `--include-forks`). Native GitHub PR Stack members (`stack:N` / `PR Stack N`, checked 2026-12-18) that diverge from a moved parent require owner restack to preserve linear ancestry—never merge-update, rebase, or force-push them. Keep queue/train (`merge_group` / `merge_trains`) and `git merge-tree` local rehearsals separate from head conflicts; never enqueue, merge on host, or push temporary refs.

## 2. Three-stage reading, offensive resolution, and landing

In each dedicated lane worktree (hosted sweep fetches live base/head OIDs and runs `git merge --no-commit --no-ff <verified-base-oid>`), read `:1:<file>` (ancestor), `:2:<file>` (current), `:3:<file>` (incoming), and both sides' commits/PRs/issues to state each side's 1-sentence intent (stopping to ask if neither source states clear intent). Reconcile hunks without inventing behavior or leaving dead aliases/shims when an approved deletion/cutover governs; regenerate lockfiles/generated outputs via project tools (inside the process sandbox for untrusted heads), `git add <file>`, verify zero `<<<<<<<` markers and zero unmerged paths, and run scoped typecheck -> tests -> formatter.

Verify `git write-tree` equals the completed commit tree and parent order matches. On the hosted sweep, load `references/routine-writes.md`, re-verify live base/head OIDs have not moved, fast-forward push once to the verified non-default unprotected head ref, and read back landed head OID and host conflict state. Stop any lane after 2 identical failed `(candidate_tree, normalized_cause)` attempts without blocking independent lanes.
