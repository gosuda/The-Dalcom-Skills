# DStack Code

DStack workflows for writing, changing, and simplifying code.

44 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-code@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-code@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-code@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-code --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-code --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-code@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-code/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-code:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-code:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| ast-grep | Use when asked to run AST-based structural search, lint, or rewrite of code when regex is too fragile. |
| cli-for-agents | Use when designing, building, or reviewing a command-line interface so coding agents and scripts can run it headlessly, covering flags, help output, stdin, errors, idempotency, dry-run, and structured output. |
| dimensional-analysis | Use when code mixes units, fixed-point precisions, scaling factors, rates, prices, shares, or conversions. |
| practice-axum | Use when writing, reviewing, or refactoring Axum services in Rust: routing, extractors, state, error responses, middleware, and serving. |
| practice-bash | Use when writing, reviewing, or refactoring Bash or POSIX shell scripts, shell test suites, and shell helper libraries. |
| practice-c | Use when writing, reviewing, or refactoring C23 userland code or Linux kernel C, including allocation, bounds, error paths, build wiring, and tests. |
| practice-cpp | Use when writing, reviewing, or refactoring C++ code, or when settling C++ design, ownership, error handling, test, or toolchain choices. |
| practice-csharp | Use when writing, reviewing, or refactoring C# and .NET code, project files, tests, and NuGet dependencies. |
| practice-dart | Use when writing, reviewing, or refactoring Dart code such as CLIs, servers, packages, and SDK upgrades. |
| practice-django | Use when writing, reviewing, or refactoring Django code, models, views, migrations, templates, or settings. |
| practice-elixir | Use when writing, reviewing, or refactoring Elixir code on the current stable line. |
| practice-express | Use when writing, reviewing, or refactoring Express code on Node.js. |
| practice-fastapi | Use when writing, reviewing, or refactoring FastAPI code. |
| practice-gleam | Use when writing, reviewing, or refactoring Gleam code on the Erlang or JavaScript target, covering module design, Result error types, gleeunit tests, and Hex dependencies. |
| practice-go | Use when writing, reviewing, or refactoring Go code, or settling a design question about errors, concurrency, modules, or tests. |
| practice-haskell | Use when writing, reviewing, or refactoring Haskell code with GHC and Cabal, and when settling picks for formatting, linting, testing, errors, or libraries. |
| practice-hono | Use when writing, reviewing, or refactoring Hono web applications, routes, middleware, validation, streaming, RPC clients, or tests. |
| practice-java | Use when writing, reviewing, or refactoring Java code, from records and sealed types to virtual threads and nullness. |
| practice-kotlin | Use when writing, reviewing, or refactoring Kotlin code. |
| practice-lean | Use when writing, reviewing, or refactoring Lean 4 definitions, proofs, tactics, and Lake packages. |
| practice-logos | Use when writing, reviewing, or refactoring LoGOs code in .lgo files, when a logos.toml sits beside go.mod, or when a Go module is migrated to LoGOs or ejected back to Go. |
| practice-lua | Use when writing, reviewing, or refactoring Lua code, tests, or rockspecs. |
| practice-mojo | Use when writing, reviewing, or refactoring Mojo code, including GPU kernels, standard library calls, and Python interop, against the Mojo 1.2 toolchain. |
| practice-nestjs | Use when writing, reviewing, or refactoring NestJS backends built from modules, controllers, and providers. |
| practice-nextjs | Use when writing, reviewing, or refactoring Next.js 16 App Router code: routes, caching, Server Actions, proxy.ts, config, error boundaries, images, or tests. |
| practice-nim | Use when writing, reviewing, or refactoring Nim code and toolchain setup. |
| practice-ocaml | Use when writing, reviewing, or refactoring OCaml code, interfaces, tests, and build files. |
| practice-odin | Use when writing, reviewing, or refactoring Odin code, or settling a design question about allocators, error handling, #soa layouts, or tests. |
| practice-php | Use when writing, reviewing, or refactoring PHP code. |
| practice-powershell | Use when writing, reviewing, or refactoring PowerShell scripts, modules, module manifests, or Pester tests for PowerShell 7 or Windows PowerShell 5.1. |
| practice-python | Use when writing, reviewing, or refactoring Python code. |
| practice-react | Use when writing, reviewing, or refactoring React 19 components, hooks, effects, Actions, transitions, or refs, or when upgrading code that still uses forwardRef, Context.Provider, ReactDOM.render, or manual memoization. |
| practice-ruby | Use when writing, reviewing, or refactoring Ruby code, from syntax and core classes to gems and tests. |
| practice-rust | Use when writing, reviewing, or refactoring Rust code under edition 2024 and current stable pins. |
| practice-scala | Use when writing, reviewing, or refactoring Scala source, sbt or Scala CLI builds, and their tests. |
| practice-spring-boot | Use when writing, reviewing, or refactoring Spring Boot code, configuration, tests, and build files in Java. |
| practice-sql | Use when writing, reviewing, or migrating SQL, schema, or migration files for any engine, including PostgreSQL, MySQL, MariaDB, SQLite, and SQL Server. |
| practice-svelte | Use when writing, reviewing, or refactoring Svelte 5 or SvelteKit 3 code, including runes, load functions, form actions, adapters, and Vite config. |
| practice-swift | Use when writing, reviewing, or refactoring Swift code, configuring Swift packages, or adopting Swift 6 concurrency and value types. |
| practice-tauri | Use when writing, reviewing, or refactoring Tauri 2 desktop and mobile apps with a Rust backend and a web frontend. |
| practice-typescript | Use when writing, reviewing, or refactoring TypeScript, JavaScript, or Node.js code, tightening strict flags and narrow types, checking JSDoc, or repairing tsc errors and broken inference. |
| practice-vue | Use when writing, reviewing, or refactoring Vue 3 single-file components, composables, and Nuxt applications built with TypeScript, Vue Router, and Pinia. |
| practice-zig | Use when writing, reviewing, or refactoring Zig code against the current stable toolchain. |
| slicing-code-context | Use when an exact symbol, path, entrypoint, or line range can bound a focused code question or patch proposal under a fixed source budget. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
