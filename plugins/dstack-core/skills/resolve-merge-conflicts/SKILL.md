---
name: resolve-merge-conflicts
description: 'Use when a merge, rebase, cherry-pick, or stash pop stops on conflicts, or when open PR/MR merge conflicts need parallel discovery and repair in a repository or explicit scope. Not for people-mediation conflicts.'
---

# Finish a stopped integration first, then sweep hosted PR/MR conflicts

Resolve tracked-file text conflicts either on an in-progress local git operation or across eligible open PRs/MRs. Never force-push, rebase published PR history, merge/enqueue on the host, or run `git reset --hard`.

## Routing and authority

- Explicit PR/MR URL targets only that PR/MR.
- Otherwise, if the current checkout (or a scanned owned worktree) is stopped with unmerged paths (`git diff --name-only --diff-filter=U`), finish that local operation with zero remote writes (local rollback before commit: `git merge|rebase|cherry-pick --abort` or `git checkout -m -- <file>`).
- With no stopped local operation (and not local-only), sweep open conflicting PRs/MRs in the verified repository (`python3 scripts/list-pr-targets.py --provider <github|gitlab> --state open --include-drafts --include-all-open` with complete pagination, or `--stack` for explicit native GitHub stacks). Load `references/routine-writes.md`: per eligible conflicting target (`CONFLICTING`/`DIRTY` or `conflict`/`has_conflicts`), only the parent fast-forward pushes one verified additive merge commit to its verified non-default, unprotected head ref and reads back the landed head. Route targets verified `MERGED` to `After a merge` in `references/routine-writes.md`. Diverged native GitHub stack members stop for owner-controlled restack rather than additive merge. Keep queue/train temporary candidates (`merge_group` / `merge_trains`) separate from head resolution; never push temporary integration refs.

## Resolution procedure

For hosted lanes, isolate each target in its own worktree (`width` caps concurrency only, parents before children), verify fresh base/head OIDs, and start `git merge --no-commit --no-ff <verified-base-oid>`. Keep forks and unpinned contributor heads read-only (`skipped_untrusted_heads`) unless covered by exact-SHA `--trust-head` (same-repo) or a credential-free, network-denied process sandbox (`--sandboxed`, plus `--include-forks` for forks).

1. Read both intents: confirm `git rev-parse --show-toplevel`, inspect `:1:<file>` (ancestor), `:2:<file>` (current), and `:3:<file>` (incoming, noting rebase/stash label shifts), and read commit messages, PRs, and linked issues to state each side's intent in one sentence (stop and ask if intent is absent from all sources).
2. Resolve hunks: preserve both intents where compatible; where incompatible, choose the side matching the integration goal, record discarded intent, invent no new behavior, and check whole functions/callers/tests across subsystem rewrites or intentional removals. Leave logically incompatible hunks unstaged and report them.
3. Regenerate, stage, and check: regenerate conflicted generated files and lockfiles with project tools (strictly inside a credential-free, network-denied sandbox for untrusted heads), `git add <file>`, verify zero unmerged paths and zero `<<<<<<<` markers, and run project typecheck, tests, and formatter on the resolution. Stop after two failed attempts on the same candidate tree (`git write-tree`) and normalized cause.
4. Finish:
   - Local path: commit merge (naming both intents and rationale), `git rebase --continue`, `git cherry-pick --continue`, or commit then `git stash drop`, verifying `git write-tree` matches the commit tree and actual parents.
   - Hosted lane: commit additive merge naming both intents and rationale, verify `git write-tree` and parents, recheck base/head OIDs have not moved, fast-forward push under routine authority, and read back landed head OID and host conflict state.

## Output

Name the path taken (`local` or `hosted sweep`). For local: per-file hunk resolutions/remainders, regenerated files, scoped check results, and `git status`. For hosted sweep: discovery coverage (`total_scanned`, pagination completeness, narrowing) and per-target base/head OIDs, merge SHA, push/conflict read-back, or skipped/blocked reason, noting that host landing remains unperformed.
