---
name: practice-ruby
description: 'Use when writing, reviewing, or refactoring Ruby code, from syntax and core classes to gems and tests. Not for other languages.'
---

# Ruby practice

Grounded against Ruby `4.0.10`, Bundler `4.1.2`, and Minitest `6.1.0` (2026-12-12). Read `Gemfile`, `Gemfile.lock`, gemspec, `Rakefile`, and `sorbet/config` first—never raise pins unasked. Target Ruby 4.0 for new code; if supporting 3.4, avoid leading `&&`/`||` continuations, `Ractor::Port`, and unrequired `Set`/`Pathname`. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `standardrb` (zero-config) or `rubocop` + `rubocop-performance`; Sorbet `sig` (`extend T::Sig`, `sorbet-runtime`, `tapioca init`; raise `# typed:` file-by-file, using `srb tc --suggest-unsafe` only on upgrades—avoid RBS `#:` comments in Sorbet); Minitest 6 (`--bisect`) + `prop_check` (shrinking); `dry-monads` `Result` + `dry-validation`/`dry-schema`; Sequel datasets; `httpx`; `Ractor::Port` (CPU-parallel, zero shared mutable state) or `async` (`Fiber::Scheduler` IO fan-out; keep raw `Thread` when unvetted native gems block M:N scheduling).

## Ruby 3.4 -> 4.0, Minitest 6 & Bundler 4 changes

| Area | Stale | Current | Since |
|---|---|---|---|
| Blocks & syntax | `{ \|x\| x.upcase }` / `_1`; bare `it` call in paramless block; `a[0, kw: 1] = 2`; trailing `&&`/`\|\|`; missing `# frozen_string_literal: true` | `{ it.upcase }`; `self.it` / `it()`; named method; leading `&&`/`\|\|` on next line (4.0); Prism default parser (`--parser=parse.y` only to bisect) + frozen-string comment | 3.4 / 4.0 |
| Runtime & process | `*nil` calling `to_a`; `<internal:...>` frames / `` `foo' `` errors; `Hash#inspect` `{"a"=>1}`; `Float("1.")` error; non-iterable `Range#size`; `Refinement#refined_class`; 3-arg `Regexp.new`; `open("\|...")`; `Process::Status#&`/`#>>`; `ObjectSpace._id2ref` | `*nil` passes no args; caller-line `'Owner#m'` frames; `{"a" => 1}`; `1.0`; `TypeError`; removed/2-arg `Regexp.new`; `Open3` or arg-vector `IO.popen`; `.exitstatus`; drop `_id2ref` | 3.3..4.0 |
| Core & extracted gems | `require "set"` / `"pathname"`; `#<Set: ...>`; stdlib `SortedSet`; args to `to_set`; `local_variables` including numbered params; `reverse_each.find`; argless `strip`; `require "cgi"`; `Net::HTTP` auto form `Content-Type`; RFC 2396 `URI`; negative `Timeout` | Core `Set` (`Set[1, 2]`) & `Pathname`; `sorted_set` gem; argless `to_set`; `Binding#implicit_parameters`; `Array#rfind`; `strip(*selectors)`; `cgi/escape`; explicit `req.content_type`; RFC 3986 + Happy Eyeballs v2 (`fast_fallback: false`), `Tempfile.create(anonymous: true)`. Declare extracted gems (`racc`, `abbrev`, `base64`, `bigdecimal`, `csv`, `drb`, `getoptlong`, `mutex_m`, `nkf`, `observer`, `repl_type_completor`, `resolv-replace`, `rinda`, `syslog`, `benchmark`, `fiddle`, `irb`, `logger`, `ostruct`, `pstore`, `rdoc`, `readline`, `reline`, `win32ole`) in gemspec | 3.3..4.0 |
| Ractors & JIT/GC | `Ractor.yield`/`#take`/`close_*` / arbitrary `Ractor.select`; `--rjit` / prod ZJIT / `--yjit-exec-mem-size` alone; `RUBY_GC_HEAP_INIT_SLOTS` | `Ractor::Port.new` (only creator calls `receive`/`close`) + `Ractor#join`/`#value`; YJIT `--yjit-mem-size` (128MiB soft) + `--yjit-exec-mem-size` (ZJIT experimental, Rust >= 1.85); `RUBY_GC_HEAP_{0..4}_INIT_SLOTS` + `GC.config`; RBS 4.3 `singleton(C)` & `rbs --inline` | 3.3..4.0 |
| Minitest 6 | `assert_equal(nil, v)`; `assert_send`; core `minitest/mock`; `MiniTest`; auto-loaded plugins; `ENV["N"]`; `--name` | `assert_nil(v)`; `assert_predicate`/`assert_operator`; `minitest-mock` gem; `Minitest`; explicit plugin require / `Minitest.load_plugins`; `MT_CPU`; `--include` & `--bisect` (`-b`) | 6.0 |
| Bundler 4 / Gems 4 | `bundle install --deployment/--without/--path/--binstubs`; bare `bundle`; `bundle inject`; `with_clean_env`/`environment`; `gem query`/`--default` | `bundle config set --local ...`; explicit `bundle install`; `bundle binstubs --all`; `bundle add`; `bundle lock --add-checksums`; `with_unbundled_env`/`Bundler.load`; `gem search`/`list` (`BUNDLE_SIMULATE_VERSION=4` previews on 2.7) | 4.0 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Prefer `Rakefile` tasks, else:

```sh
timeout 300 bundle install && timeout 300 bundle exec rake test
timeout 120 bundle exec standardrb && timeout 300 bundle exec srb tc
```

Use `bundle exec minitest --bisect` for order-dependent failures and `rake test:fu` when defined.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
