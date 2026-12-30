---
name: weekly-review
description: 'Use when asked to summarize authored work over the last week or a named date range, commit range, or branch. Not for source or remote-system changes.'
disable-model-invocation: true
---

# Weekly review

Summarize git commit history in chat for `weekly` mode (default: `7 days ago` through `yesterday`, overridden by `date_range`) or `range` mode (required `range` ref, branch, or date span). Read-only: write zero files and mutate zero git state.

## 1. Validate repo and gather git history

Resolve repo root via `git -C <session_cwd> rev-parse --show-toplevel`; if not a git repo, abort immediately with `"Weekly review requires a git repository."` (`weekly`) or `"Not a git repository."` (`range`).

Run exact read-only queries (for date spans in `range` mode, pass `HEAD` with `--since="<since>" --until="<until>"`):
- Commits:
  - `weekly`: `git log --since="<since>" --until="<until>" --pretty=format:"%h %s" --no-merges`
  - `range`: `git -C <repo_root> log --oneline --date=short --format="%h %ad %s" <range>`
- Authors:
  - `weekly`: `git shortlog -sne --since="<since>" --until="<until>" --no-merges HEAD`
  - `range`: `git -C <repo_root> shortlog -sne <range>` (omit section if shortlog fails in `range` mode)

Fail fast on non-zero git exit (`"Git command failed: <stderr excerpt>."`, returning any prior gathered data) or empty window (`"No commits found in the specified date range."` with zero fabricated prose).

## 2. Render chat report

- `weekly`: (1) Executive summary (`2-4` sentences), (2) Work classification (`feature`, `fix`, `refactor`, `docs`, `test`, `chore`), (3) Author statistics, (4) Raw commit log.
- `range`: range label, total commit count, `<short-hash> <date> <subject>` lines, and author counts when available.
