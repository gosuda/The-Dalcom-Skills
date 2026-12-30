---
name: practice-elixir
description: 'Use when writing, reviewing, or refactoring Elixir code on the current stable line. Routes the work through the compiler type checker, ExUnit, and Mix gates. Not for Erlang-only modules or asset pipelines.'
---

# Elixir practice

Grounded against Elixir `1.20.5` and Erlang/OTP `29.2` (2026-12-12). Read `mix.exs` (`elixir:`, `def cli`, `aliases`, `deps`), `.tool-versions`, `.formatter.exs` (`Phoenix.LiveView.HTMLFormatter` for `.heex`), `config/{config,runtime}.exs` (`runtime.exs` forbids `import`), and `mix.lock` first—never raise pins or hand-edit `mix.lock` (record audit exceptions in `mix.exs` `:hex` `ignore_advisories`/`ignore_retirements`). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- Built-in gradual set-theoretic type checker (`mix compile --warnings-as-errors`; keep `Dialyxir` only for `@spec` audits); stdlib `JSON` (`JSON.decode/1`, `JSON.encode_to_iodata!/1`, 1.18+) over `Jason`; `Req` (`Req.Test`) over `Tesla`/`HTTPoison`; `Bandit` over `Cowboy`; `StreamData` (`ExUnitProperties`) over `PropCheck`; `Credo` (`only: [:dev, :test], runtime: false`); `Oban` over custom `GenServer` job queues.

## Elixir 1.18 -> 1.20 changes

| Stale | Current | Since |
|---|---|---|
| Plain `mix compile`; `elixirc_options: [warnings_as_errors: true]`; `xref: [exclude: ...]` | `mix compile --warnings-as-errors` (checks patterns, guards, clauses, anon fns, protocols, maps; `dynamic()` is a range); `elixirc_options: [no_warn_undefined: ...]` | 1.18..1.20 |
| `unless cond`; `'abc'`; `List.zip/1`; `Tuple.append/2`; `Module.eval_quoted/3`; `<%#` EEx comment; recursive pattern `foo(x = {:ok, y}, x = y)` | `if !cond`; `~c"abc"` (run `mix format --migrate` in a dedicated reviewed commit, avoiding macro-heavy files); `Enum.zip/1`; `Tuple.insert_at/3`; `Code.eval_quoted/3`; `<%!--` / `<% #`; non-recursive bindings | 1.18 |
| Unmatched `%URI{uri \| path: x}`; 3rd callback arg on `File.cp(_r)/3`; `mix cmd --app a` / `mix do a, b`; `project/0` `:preferred_cli_env`; positional `Node.start(n, h)`; `defstruct` Regex default | `%URI{} = uri` or `%{uri \| path: x}`; `on_conflict: cb`; `mix do --app a` & `mix do a + b`; `def cli` (`:default_task`, `:preferred_envs`, `:preferred_targets`); `Node.start(n, opts)`; build Regex defaults in `new/0` (OTP 28+) | 1.18 / 1.19 |
| `ParallelCompiler.async/1`; `File.stream!(p, modes, lines)`; `<<x::size(var)>>`; `Logger.enable/disable` & Logger backends | `ParallelCompiler.pmap/2`; `File.stream!(p, lines, modes)`; `<<x::size(^var)>>`; `Logger.{put,delete}_process_level` & `:logger` handlers via `Logger.add_handlers/1` | 1.20 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (run `credo`/`dialyzer` when configured in `mix.exs`):

```sh
timeout 300 mix format --check-formatted && timeout 600 mix compile --warnings-as-errors
MIX_ENV=test timeout 900 mix do compile --warnings-as-errors + test --warnings-as-errors
timeout 300 mix deps.unlock --check-unused && timeout 300 mix hex.audit
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
