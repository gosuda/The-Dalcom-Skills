---
name: practice-logos
description: 'Use when writing, reviewing, or refactoring LoGOs code in .lgo files, when a logos.toml sits beside go.mod, or when a Go module is migrated to LoGOs or ejected back to Go. Not for plain Go work that never mentions logos.'
---

# LoGOs practice

Grounded against LoGOs `go1.27.5` (2026-12-12). Respect `go.mod`/`go.work` `go` lines, `logos.toml`, and tree `AGENTS.md` first—never raise pins, add `logos.toml`, convert Go->LoGOs, or eject unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Only `logos` compiles/tests `.lgo` (`go build`/`go test`/`golangci-lint` ignore `.lgo`; no `.lgo` formatter exists per `SPEC.md` Sec 1.3—hand-format `.lgo` and run `gofmt` on `.go`). Never mix `.go` and `.lgo` in one package/module (`correctness::mixed_package`/`mixed_module`; isolate generated Go in a separate imported package).
- `logos.toml` defaults: `[build] cgo = "forbid"` (`cgo_allowlist` glob required for `import "C"`), `opt_level = "O2"`, `target_cpu = "deterministic"` (`GOAMD64=v3`, `GOARM64=v8.2`); `[lints]` `correctness` & `concurrency` = `forbid` (unsuppressible; `//logos:allow` on them triggers `allow_forbidden_rule`), `slop` & `complexity` = `deny` (suppressible via `//logos:allow(<rule>)`), `perf`/`style`/`suspicious`/`portability` = `warn`; `[lints.thresholds]` depth `3`, cognitive `15`, lines `60`, params `4`, `max_ctfe_steps` `100000`.
- Support packages: `logos/{rt,sync,arena,io,enum,json}` and virtual `comptime` (declare project tools via `go.mod` `tool` directives; test with `logos test` + `testing.F` fuzzing in `_test.lgo`).

## LoGOs idioms & lint invariants

| Area | Avoid (fails or stale) | Write instead |
|---|---|---|
| Errors (`?`, `errdefer`) | `if err != nil` boilerplate; nested `f(g()?)` (`misplaced_try`); `?` on custom error types; reading results before `err == nil` (`result_before_error_check`); `defer tx.Rollback()` on success; dropped errors (`discarded_error`) or `%v` (`err_chain_reset`) | Standalone `x := g()?` / `f()?` (exact `error` return on callee & caller); `defer closeFn()?` to join cleanup errors; `errdefer tx.Rollback()?` (runs on error/panic/`Goexit`; skipped if a later deferred fn panics after ok return); `fmt.Errorf("...: %w", err)` |
| Non-nil `*T` vs `*T?` | Uninitialized `var p *T` / `new(S)` / `S{}` with `*T` fields (`nonnil_uninitialized`); `nil` -> `*T` (`nil_to_nonnil`); `make([]*T, n)` (`n > 0`); field nil-narrowing or narrowing across `&x`/`goto`; unguarded Go ptr -> `*T`; `a ?? b \|\| c` precedence confusion | Optional `*T?` (`u?.Name ?? "anon"`); `make([]*T, 0, n)`; `v := m[k] ?? d` (`m[k]` is `V?`); copy field to local to narrow; nil-check Go pointers (`MustNonNil` panics); note `??` binds looser than `\|\|` (right-associative) |
| Unions, properties & conformance | `~` in value unions (`open_union_value`); non-member assign (`union_nonmember`); partial `switch x.(type)` (`nonexhaustive_switch`); property fields without `: I` (`property_requires_conformance`) or `&c.Prop` (`property_address`); `_logos_*`/`Logos_*`/`*_logosct*` names | Closed union terms without `~`; exhaustive type switch (cover all members + `nil`, or `default`); `type S struct : I, J { ... }` (ptr receiver for R/W properties); note Go importers see unions as interfaces, `*T?` as `*T`, properties as `Logos_Get*/Set*`, and const views unchecked |
| Chains, strings, generators & views | Loops over `filter`/`map`; mutating chain lambdas or untyped lambdas; `fmt.Sprintf`; `t.0`; `f(x = 1)`; closure `iter.Seq` with `return val`; proc-exit loop `defer`; mutating `const []T`/`*T`/`map`; expecting struct defaults `F T = expr` on `var x T`/`new(T)`; arbitrary-shape array math | `xs.filter(x => x > 0).map(...)` (`find`/`first`/`last`/`get` -> `T?`; `limit = N` is the only named arg); `$"User {name}"` (`{{`/`}}`); `t.name`; `yield` generators; `scope defer`; `logos/rt.Freeze`; `T{A: 1, ..src()}`; power-of-two `<=64B` SIMD arrays (`+ - * / & \| ^`, `.sum/.min/.max/.dot`) |
| `comptime` | Dot-imported or runtime `comptime`; guessing `reflect` names; `unsafe.Sizeof`; `ViewAs` on non-POD/short slices; expecting `const if` to typecheck dead branch | Named `import "comptime"`: `{IsStruct,IsArray,IsInterface,Len,Elem,SizeOf,AlignOf,HasPointers,HasUnexported,TypeOf,Error,Fields,ViewAs}` (`const for _, f := range comptime.Fields[T]()` + `val.[f]`; `const switch T`; `<=1MB` const, `<=4096` node chain; POD host-endian `ViewAs`) |
| Concurrency & directives | Bare `go f()` (`unsupervised_goroutine`), `WaitGroup`/`errgroup`, `return` in group child, group in non-`error` fn; raw `sync.Mutex`; atomic ptrs; bare channel send/recv outside bounded `select` | `go group (ctx, limit = 8) { go { ... } }` (panics -> `*logos/rt.PanicError`, net IO wakes `<=100ms` on cancel); `logos/sync.Locked[T]` `.WithLock` (no relock/leak) & `Hot[T]`; `select` with done/default/timeout (bare `<-ctx.Done()` ok); `//logos:{sizeof,offsetof,alignof,zeroalloc,guardedby,atomic,requires,acquires,releases,rodata}` |

## Verify

Consent or credential-free sandbox required on untrusted checkouts:

```sh
timeout 30 logos version && timeout 300 logos lint ./... && timeout 300 logos build ./...
timeout 120 logos vet ./... && timeout 600 logos test -race ./... && timeout 60 sh -c 'test -z "$(gofmt -l .)"'
d=$(mktemp -d) && timeout 600 logos eject -o "$d/out" && (cd "$d/out" && timeout 600 go build ./...)
```

- Add `timeout 600 logos conc test ./...` when using `go group` or `Locked[T]`. Ejected Go requires upstream Go `>= 1.27.2` to compile and `>= 1.27.5` to ship (fixes high-severity `net/http`, `mime/multipart`, `encoding/json` DoS).
- Toolchain fork (`src/`): bootstrap from upstream `go` (`unset GOROOT GOTOOLCHAIN`, `(cd src && env GOROOT_BOOTSTRAP="$bootstrap_root" ./make.bash)`), export `GOROOT="$PWD" PATH="$PWD/bin:$PATH" GOTOOLCHAIN=local`, and verify with `./run.bash --no-rebuild` plus `-count=1` on `cmd/go` (`Script/^logos_`) and `cmd/internal/testdir` (`Test/logos/`).

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
