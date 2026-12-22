---
name: ast-grep
description: 'Use when asked to run AST-based structural search, lint, or rewrite of code when regex is too fragile. Not for plain text or regex search, which belongs to grep, or for resolving types, references, or callers, which needs the language server or compiler.'
---

# Structural search and rewrite with ast-grep

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Use this when the task is about code shape (a call, function, class, or import that looks a certain way) rather than about text. ast-grep matches syntax trees, not bytes: if you catch yourself reaching for regex syntax such as `.*`, `\w`, alternation, or a character class, the task is lexical and you want grep instead. If you need types, references, or callers resolved semantically, you want the language server or compiler instead. Only structural work belongs here.

Everything here is local. Searching reads nothing but the tree. A rewrite changes every file it matches, including an ignored file that you pass as a path, and `git` can restore only committed content. Neither the helper nor `ast-grep scan` checks that a target is tracked or clean. Before you apply a rewrite, run `git --literal-pathspecs ls-files --error-unmatch -- <files>` and `git --literal-pathspecs status --short -- <files>` on the exact files in the preview. Literal pathspecs keep brackets and other glob characters in a filename from matching another file. If the first command fails or the second prints a line, first copy each untracked, ignored, or changed file to a folder outside the repository, and roll that file back from the copy. Use the same literal-pathspec form for any Git rollback; when rollback cannot name the exact file, stop before apply. Pattern rewrites go only through the helper's dry-run-then-apply flow. YAML rules with a `fix` go through `ast-grep scan`, which previews the diff by default; read that diff before you pass `--update-all`. Nothing here mutates remotes, credentials, or published artifacts.

## What you need up front

A pattern, always single-quoted in the shell so `$VAR` reaches ast-grep unexpanded. A language (`--lang`) or a target path whose extension detects it (stdin patterns always need `--lang`). For a rewrite, a rewrite template plus one or more target paths (current directory when omitted). Optional extras: repeatable include/exclude globs (`!` excludes), context lines, JSON output.

Pattern syntax in brief: `$VAR` matches any single node, `$$$ARGS` matches zero or more nodes, `$_` matches any node without capturing. A pattern is code, not regex.

Invoke `ast-grep`, never `sg`: on Linux, `sg` is also a system command, shipped by shadow-utils or util-linux, that runs a shell or command under another group.

## Validate, then search

Never search with an unvalidated pattern. Run:

```sh
python3 scripts/ast_grep_helper.py validate '<pattern>' --lang <L>
```

Exit 0 means ast-grep parses it cleanly and you may proceed. Exit 2 means malformed, and the helper prints the parsed pattern tree with the ERROR node marked, so fix the pattern and re-validate. If the ast-grep binary is absent, validation degrades: it checks only for regex smell, warns, and `replace` will exit 2 without running, so install ast-grep before going further.

If a search unexpectedly matches nothing, work this ladder in order: re-validate the pattern; check the dialect (`tsx` is not `ts`, and the wrong one silently matches nothing); run `ast-grep run -p '<pattern>' -l <L> --debug-query=pattern` and look for `ERROR`; inspect the target's real tree with `--debug-query=ast` on a snippet you know should match; reproduce in the online playground. Touch no files until a correct match is confirmed.

## Rewrite in two passes, never one

A rewrite is a dry run first, eyes on the diff, and only then an apply:

```sh
python3 scripts/ast_grep_helper.py replace '<pattern>' '<rewrite>' --lang <L> <paths>
python3 scripts/ast_grep_helper.py replace '<pattern>' '<rewrite>' --lang <L> <paths> --apply
```

Read the dry-run diff and the `N matches across M files` count. If the blast radius is wrong (too wide, too narrow, the wrong shape), stop. Tighten meta-variables, add `--lang`, add context, and re-run the dry run. Never `--apply` a diff you have not approved. The helper writes through a separate `--update-all` pass; keep it that way, because combining `--json` and `--update-all` makes `--json` silently win and the write is dropped with no error.

Before a structural migration, inventory the distinct syntactic roles carrying the changed contract: declarations, construction expressions, destructuring patterns, reconstruction paths, accessors. A pattern matching one role does not cover the others, so review an example from every affected role and record how each migrates. Match counts never prove semantic completeness.

If the apply pass fails partway, whatever ast-grep wrote stays written: never report done. Restore each target from the copy you made, or from `git` when you made no copy, and re-run the full dry-run/apply sequence.

## For larger rule sets

Complex tasks graduate to YAML rule files (`sgconfig.yml`, `ast-grep new project`) with `rule`, `fix`, `inside`, `any`, and `matches` fields; load `references/rule-config.md` to author them. Drive them with `ast-grep scan` and `ast-grep test` directly rather than the helper.

## References

| File | Load when |
|---|---|
| `references/recipes.md` | Looking up a per-language search or rewrite pattern and its AST gotchas (TS/JS, Python, Rust, Go, Java, Kotlin, C, C++) |
| `references/rule-config.md` | Authoring YAML rules (`sgconfig.yml`, atomic/relational/composite rules, `utils`, or `constraints`) |

## What each command reports

`validate` exits 0 for a clean pattern, 2 for a malformed one (with the pattern debug tree), plus advisory regex-smell hints on stderr. A dry-run `replace` prints a compact unified diff and an `N matches across M files` summary and modifies nothing. `replace --apply` updates the matched files via `--update-all` and prints a confirmation line. A direct `ast-grep` search reports matched code locations.
