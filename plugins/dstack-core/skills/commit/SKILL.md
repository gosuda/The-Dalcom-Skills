---
name: commit
description: 'Use when asked to commit working-tree changes as typed atomic local commits. Not for push, PR, or remote publication: use commit-push-pr.'
---

# Git commit

Author typed atomic local commits (`create`, default) or reword local commit messages with byte-identical trees (`rewrite`). Local-only and reversible; push and PR/MR work belong to `commit-push-pr` (or `commit-push-current-branch` for user-only direct branch pushes).

## 1. Verify checkout, index, and conventions

Verify actual repo root, `.git` identity, `HEAD`, and parent match intended checkout before trusting shell-cwd probes; record pre-existing staged entries and never sweep unapproved foreign index state. Probe `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, and default branch via `git rev-parse --abbrev-ref origin/HEAD` (fallback `gh`/`glab repo view` on verified remote; unresolved -> `DEFAULT_BRANCH_UNRESOLVED`). Follow repo commit conventions in context, else recent commit style, else conventional commits (`fix:` over `feat:` when ambiguous; imperative outcome subject; `!` or `BREAKING CHANGE:` footer whenever a breaking change is present; zero PII/secrets, zero AI attribution or AI `Co-authored-by`, keeping exact human `Co-authored-by` trailers only for ported work).

## 2. Create atomic commits

- Empty `git status` stops with nothing to commit. On default branch with work, verify unused `<type>/[issue-]<description>` (`<50` chars) and `git checkout -b <branch-name>` automatically (leaving out-of-scope/`exclude:<paths>` files uncommitted); detached HEAD commits directly.
- Partition by mechanism and contract dependency (keep breaking signature/contract cutovers and all in-scope caller migrations in the same buildable commit; keep standalone formatting/lint sweeps separate, while keeping repair-required formatting with its owning concern). When one file holds two mechanisms, isolate hunks with external-diff-disabled unified patches and `git apply --cached <patch>`, verifying staged blobs and final tree equality.
- Run configured repo typechecker/linter per group before staging (skip failing groups and report). Write message to an external temp file and commit named paths only (`git add file1 ... && git commit -F <msg-file> -- file1 ...`, omitting trailing pathspecs only for hunk-staged files after confirming `git diff --cached` holds solely that group; never `git add -A` or `git add .`). Verify `git status` and report hashes, subjects, and excluded paths.

## 3. Reword messages (`rewrite`)

Record `git log` metadata, per-commit `^{tree}` SHAs, and author/committer dates across `<range>`; require explicit user confirmation if `git branch -r --contains <sha>` shows any target is pushed. Reword via `git rebase` + `GIT_SEQUENCE_EDITOR` / `git commit --amend` preserving `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` by position, and verify `git diff <old>..<new>` is empty (aborting and restoring refs from reflog on any drift).
