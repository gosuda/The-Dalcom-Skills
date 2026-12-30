# Git-branchless recipes + decision rubric

Copy-paste sequences for `git-branchless 0.11.1` (grounded 2026-08-26: <https://github.com/arxanas/git-branchless/wiki>).

## Core recipes

1. Fresh detached-HEAD work (`branchless.undo.createSnapshots=true` snapshots pre-switch edits):
   `git fetch origin && git switch --detach origin/main` -> edit -> `git commit -m "Add checkpoint"` (create branch only at publish time).
2. Mid-stack fixup into ancestor `<B>` (auto-restacks descendants; or use `git absorb`):
   `git commit --fixup <B> && git move -s HEAD -d <B> --fixup`
3. Reorder/move subtree in-memory (`--merge` for interactive conflict resolution, `--on-disk` if working tree needed):
   `git move -s <src> -d <dest>`
4. Split whole files out of `<commit>` (child by default; `--before` for parent; `--detach` to restack onto split):
   `git split <commit> <files>...`
5. Rebase all local stacks onto `origin/main` (always inspect summary for skipped conflicting stacks, then resolve):
   `git sync --pull` -> if skipped: `git sync --pull --merge` or `git move -b 'stack()' -d origin/main --merge`
6. Undo / soft-hide (replaces `git reset --hard` and `git branch -D`):
   `git undo -i` (cannot revert untracked files or mid-merge before `git merge --abort`); `git hide [-r] [--no-delete-branches] <root>` (`git unhide` restores).
7. Test/bisect every commit in stack (revset is positional; exposes `BRANCHLESS_TEST_COMMIT`, `BRANCHLESS_TEST_COMMAND`):
   `git test run --exec 'forge test' [--search binary] [--jobs 0] 'stack()'` and `git test show --exec 'forge test' 'stack()'`
8. Publish explicitly requested feature stack (`../SKILL.md` + `routine-writes.md`; refuse `main`/`master`/`release/*`/default/protected/unknown refs; never `git submit` or force-push):
   Bottom-up verify remote tip is absent or ancestor -> `git push --no-follow-tags <verified-remote-url> <full-oid>:refs/heads/<feature>` -> read back ref (open PR/MR only if requested). Post-merge cleanup: `git sync --pull && git hide -r <merged-draft-tips>` (optional rare `git gc`).
9. Edit an old commit `<target>` (3 trade-offs):
   - A (cheapest, invalidates build cache): `git switch --detach <target>` -> edit -> `git amend`
   - B (test at tip first): `git switch --detach <tip>` -> edit -> `git commit --fixup <target> && git move -s HEAD -d <target> --fixup`
   - C (preserve intermediate build trees): `git switch --detach <tip> && git commit -m "fix" && git move -s HEAD -d <after-target> --insert && git move -s <fix> -d <target> --fixup`

## Decision rubric

- Buried fix -> Recipe 2 (`commit --fixup` + `move --fixup`); squash two commits -> `git move -s <child> -d <parent> --fixup`.
- Reword messages across revset -> `git reword <revset> -m '...'`; split files -> `git split`; reorder -> `git move -s <src> -d <dest>`.
- Replace `git rebase -i` with `move`/`reword`/`split`/`amend`; replace `git reset --hard` with `git undo -i` or `git hide -r`.
