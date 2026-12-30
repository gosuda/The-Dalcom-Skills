# Recovery, undo, and safety semantics

Grounded 2026-08-26 (<https://github.com/arxanas/git-branchless/wiki>). Never combine recovery with `--force` or `--no-verify`.

## 1. Event log, GC, and `git undo`

`.git/branchless/` records whole-repo reference transactions and tracked working-copy snapshots (`branchless.undo.createSnapshots=true` default), surviving branch deletions unlike single-ref `git reflog`. Local to the repo (never cloned). Visible smartlog commits are pinned against GC via `pre-auto-gc` even without branches; `git hide` commits expire under standard `gc.reflogExpire` unless a branch points at them.

- `git undo` (prompt), `git undo -i` (interactive state browser), `git undo -y` (immediate): reverts commits, amends, rebases, merges, branch moves/deletes, hides/unhides, and checkouts. Cannot revert mid-merge (`git merge --abort` first), untracked files, or another clone's history.

## 2. `git restack`, speculative merges, `hide`/`unhide`, and snapshots

- Abandoned commits (`X` marker in `git sl` when a parent was rewritten via plain `git commit --amend` or an aborted disk rewrite): `git restack` (all `draft()`), `git restack <commit>`, or `git restack --merge` (interactive conflict resolution; `branchless.restack.warnAbandoned=true`, `preserveTimestamps=false`).
- Speculative merges (`git sync` / `git move` without `--merge`): probe conflicts in-memory, skip conflicting subtrees without touching the working copy, and print `Skipped commits: ...` in the summary. Always read the summary and re-run `git sync --pull --merge` or `git move -b 'stack()' -d origin/main --merge`.
- Soft delete: `git hide <commit>`, `git hide -r [--no-delete-branches] <root>`; restore via `git unhide <commit>` or `git undo`.
- Manual working-copy snapshots (`create` and `restore` both run `git reset --hard HEAD`, ignoring untracked/ignored files and overwriting untracked files sitting on `HEAD`-tracked paths): always inspect `git ls-files --others` and back up needed untracked files outside the repo (plus current tracked edits before `restore`) prior to running `git branchless snapshot create` / `git branchless snapshot restore <oid>`.
- Diagnostics: `git branchless bug-report` (includes branch names, commit messages, and managed hook text, no file diffs; inspect before sharing).

## 3. Plain-Git anti-patterns and triage order

| Avoid | Branchless replacement |
|---|---|
| `git reset --hard <SHA>` | `git undo -i` |
| `git rebase --abort` loop | `git move -b HEAD -d <dest> -m` (`--merge`) |
| `git push --force` to fix local mistake | `git undo` locally; fast-forward feature push (`recipes.md` Recipe 9) |
| `git branch -D <branch>` | `git hide -r <tip>` (`git unhide` recoverable) |
| `git checkout .` / `git restore .` | Copy out `git ls-files --others`, then `git branchless snapshot create` |
| `git stash drop` | Detached-HEAD commit + `git hide` |
| `git commit --amend` on ancestor | `git amend` (auto-restacks descendants) |

Triage: (1) run nothing destructive -> (2) `git sl` -> (3) `git undo -i` -> (4) `git restack` on `X` subtrees -> (5) `--merge` on skipped `sync`/`move` stacks -> (6) `git reflog` if a crash bypassed the event log -> (7) `git branchless bug-report`.
