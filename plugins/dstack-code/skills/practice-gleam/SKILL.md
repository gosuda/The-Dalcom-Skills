---
name: practice-gleam
description: 'Use when writing, reviewing, or refactoring Gleam code on the Erlang or JavaScript target, covering module design, Result error types, gleeunit tests, and Hex dependencies. Not for Erlang or Elixir source in the same application.'
---

# Gleam practice

Grounded against Gleam `1.19.2`, `gleam_stdlib` `1.3.1`, and Erlang/OTP `29` (2026-12-12). Read `gleam.toml` (TOML `1.1`; tool configs live under `[tools.<name>]`), `manifest.toml`, `src/`, `dev/`, `test/`, and CI first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks and conventions

- Picks: `glinter` (`gleam run -m glinter` after build; errors on `panic`/`todo`, warns on `assert_ok_pattern`, discarded/stringly errors, missing annotations, `echo`, `string.inspect`; suppress via standalone line `// nolint:`); `qcheck` (`qcheck.given`); official `gleam_{time,json,http,erlang,otp,javascript}`; `wisp` on `mist`; `simplifile`, `argv`, `envoy`.
- Conventions: namespace every module under `src/<pkg>/` (`src/<pkg>/internal` is private; singular names, `Json` not `JSON` so BEAM avoids `j_s_o_n`, qualified calls `list.map`); use `use <- bool.guard(when:, return:)` over boolean `case` (`case if` guards cannot call functions or prove exhaustiveness alone); declare opaque zero-ctor `pub type Buffer` over `Dynamic` for `@external`; place `pub fn ..._test()` with `assert a == b` in `test/<pkg>_test.gleam` (`gleeunit.main()`).

## `gleam_stdlib` 1.3 & Gleam 1.19 changes

| Stale | Current | Since |
|---|---|---|
| `list.range(1, 10)`; `result.then` / `result.unwrap_both`; `function.tap`; `string_builder` / `bytes_builder` | `int.range(from: 1, to: 11, with: acc, run: ...)` (exclusive `to`); `result.try` / explicit `case`; `result.map` or binding (`*_builder` removed) | stdlib 0.68..0.71 |
| `gleam/{iterator,regex,queue}`; `string.byte_size`; `dynamic.decode3` / `dynamic.from` | `gleam/{yielder,regexp,deque}` packages; `string.code_unit_size` (or `bit_array.from_string` + `byte_size` for UTF-8); `gleam/dynamic/decode` & typed `dynamic.{string,int,...}` | stdlib 0.50..1.3 |
| `x \|> f(y)` meaning `f(y)(x)`; `.erl` Erlang output; mandatory `--out` on `gleam export package-*` | `x \|> f(y)()` (1.18); `todo` in constants & `gleam export escript` (1.17); JS fieldless variant singletons (1.18); direct BEAM abstract forms with Gleam line traces (`compile-package --no-beam` emits `.erl` without `.app`) & stdout `gleam export package-{information,interface}` (1.19) | Gleam 1.17..1.19 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`gleam check` lacks `--warnings-as-errors`; use `gleam build`):

```sh
timeout 300 gleam format --check src test && timeout 300 gleam build --warnings-as-errors && timeout 300 gleam test
# Add `--target javascript` when targeting JS, and `timeout 300 gleam run -m glinter` when glinter is configured.
```

## References

Load `references/{practices,common-failures,security,concurrency,testing,versions-and-sources}.md` as needed.
