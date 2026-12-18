# DStack Code

DStack workflows for writing, changing, and simplifying code. Install it with `claude plugin install dstack-code@dstack` in Claude Code or `codex plugin add dstack-code@dstack` in Codex; Claude Code invokes its skills as `/dstack-code:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- Structural search or a codemod where regex is too fragile: `/skill:ast-grep`.
- Designing, building, or reviewing a command-line interface so coding agents and scripts can run it headlessly (flags, help output, stdin, errors, idempotency, dry-run, structured output): `/skill:cli-for-agents`.
- Dependency upgrades, CVE sweeps, and major releases: core `/skill:deps-upgrade`, with core `/skill:ground-latest` to pick the target versions.
- Units, rates, money, or fixed point: `/skill:dimensional-analysis`. A question bounded by one symbol, path, or line range: `/skill:slicing-code-context`.
- Writing or reviewing code in one language or framework: the matching practice skill, which carries dated versions, one pick per job, and the rules that stale memory gets wrong. Languages: `/skill:practice-typescript` (TypeScript, JavaScript, and Node.js), `/skill:practice-python`, `/skill:practice-rust`, `/skill:practice-go`, `/skill:practice-c`, `/skill:practice-cpp`, `/skill:practice-java`, `/skill:practice-kotlin`, `/skill:practice-csharp`, `/skill:practice-swift`, `/skill:practice-ruby`, `/skill:practice-php`, `/skill:practice-sql`, `/skill:practice-bash`, `/skill:practice-powershell`, `/skill:practice-logos`, `/skill:practice-nim`, `/skill:practice-odin`, `/skill:practice-ocaml`, `/skill:practice-mojo`, `/skill:practice-zig`, `/skill:practice-elixir`, `/skill:practice-haskell`, `/skill:practice-lua`, `/skill:practice-dart`, `/skill:practice-scala`, `/skill:practice-gleam`, `/skill:practice-lean`. TLA+ and Alloy specs: dstack-testing `/skill:tests-advanced` (`writing-tla-plus-specs.md` reference).
- Frameworks: `/skill:practice-react`, `/skill:practice-next`, `/skill:practice-svelte`, `/skill:practice-vue`, `/skill:practice-express`, `/skill:practice-nestjs`, `/skill:practice-hono`, `/skill:practice-spring-boot`, `/skill:practice-django`, `/skill:practice-fastapi`, `/skill:practice-axum`, `/skill:practice-tauri`.
