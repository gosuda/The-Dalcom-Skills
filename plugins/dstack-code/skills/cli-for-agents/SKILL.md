---
name: cli-for-agents
description: 'Use when designing, building, or reviewing a command-line interface so coding agents and scripts can run it headlessly, covering flags, help output, stdin, errors, idempotency, dry-run, and structured output. Not for driving or profiling an existing CLI in a terminal.'
---

# CLI for agents

Design, build, or review CLIs so headless agents and scripts execute them deterministically. Review mode is strictly read-only; design/build mode edits only named local CLI source, help text, and tests (VCS rollback; zero remote/credential/release mutations). Ask which CLI to target if none is named.

## Nine mandatory CLI rules

1. Non-interactive first: expose every input as a flag (prompt interactively only when flags are absent AND `stdin` is a TTY).
2. Layered discovery: keep top-level output concise (`mycli` -> `mycli <subcmd> --help`), never dumping the full manual on every call.
3. Actionable `--help`: include options, defaults, and copy-pasteable `Examples:` on every subcommand.
4. Pipeline composability: accept `--stdin` for structured/bulk payloads, avoid fragile positional args, and support single-value or JSON output modes.
5. Fail fast with actionable errors: on invalid args or missing required flags with non-TTY `stdin`, exit non-zero immediately printing the error, a valid example call, and any choice-listing command.
6. Idempotent retries: repeated runs of a succeeded command are safe no-ops or return explicit already-done status.
7. Guarded mutations: support `--dry-run` previews plus headless `--yes`/`--force` confirmation bypasses; `--help`, `--dry-run`, and validation never mutate state or contact remotes.
8. Consistent grammar: uniform `mycli <resource> <verb>` (or single chosen order) across all commands.
9. Structured stdout: emit parseable key-value lines or JSON with concrete IDs, URLs, paths, and durations instead of spinners/prose.

## Build, review, and offline contract derivation

- Build: migrate in-scope CLI callers atomically when refining flags; before breaking published flags, exit codes, or machine-readable stdout consumed by out-of-scope external callers, preview old vs new contracts and get explicit human approval. Verify every touched subcommand locally via `--help`, closed-stdin (`</dev/null`) missing-flag non-zero exit, `--dry-run`, and safe local fixture runs (reporting unrun checks if the host cannot build).
- Review: audit every in-scope command against all 9 rules and return a pass/gap table with `file:line` and minimal fix.
- Offline contract derivation: resolve the actual binary behind any launcher, record version + local schema, and execute only documented offline/dry-run modes inside a network-blocked, credential-free disposable sandbox with synthetic inputs, capturing stdout, stderr, and exit codes separately (halting on any external socket attempt or missing sandbox).
