---
name: ast-grep
description: 'Use when asked to run AST-based structural search, lint, or rewrite of code when regex is too fragile. Not for plain text or regex search, which belongs to grep, or for resolving types, references, or callers, which needs the language server or compiler.'
---

# Structural search and rewrite with ast-grep

Match and rewrite syntax trees (`$VAR` single node, `$$$ARGS` 0+ nodes, `$_` wildcard; always single-quote patterns in shell; invoke `ast-grep`, never Linux `sg`). Route lexical/regex tasks to `grep` and semantic type/reference/caller resolution to the LSP or compiler. Local files only; zero remote/credential mutations.

## 1. Snapshot untracked/dirty targets and validate patterns

Before any rewrite, check previewed files with `git --literal-pathspecs ls-files --error-unmatch -- <files>` and `git --literal-pathspecs status --short -- <files>`; back up any untracked, ignored, or dirty target outside the repo first so partial failures roll back cleanly.

Validate every pattern before searching (`--lang <L>` required for stdin or ambiguous extensions; `tsx != ts`):

```sh
python3 scripts/ast_grep_helper.py validate '<pattern>' --lang <L>
```

Exit `0` parses cleanly; exit `2` prints `ERROR` nodes to fix (if `ast-grep` binary is missing, install it first—`replace` exits `2` without it). Debug unexpected zero matches via dialect check -> `ast-grep run -p '<pattern>' -l <L> --debug-query=pattern` -> `--debug-query=ast` on a known snippet.

## 2. Two-pass dry-run and atomic cutover

Inventory every syntactic role carrying a breaking contract cutover (declarations, constructors, destructuring, accessors) so no old form or shim survives. Always preview before applying (never combine `--json` and `--update-all`, which silently drops writes):

```sh
python3 scripts/ast_grep_helper.py replace '<pattern>' '<rewrite>' --lang <L> <paths>
python3 scripts/ast_grep_helper.py replace '<pattern>' '<rewrite>' --lang <L> <paths> --apply
```

Tighten meta-variables/context if dry-run blast radius (`N matches across M files`) is wrong; restore from external backup or `git --literal-pathspecs` if `--apply` fails mid-run. For multi-rule structural rules (`sgconfig.yml`), load `references/rule-config.md` and run `ast-grep scan` (inspecting diff before `--update-all`) + `ast-grep test`; load `references/recipes.md` for per-language AST gotchas.
