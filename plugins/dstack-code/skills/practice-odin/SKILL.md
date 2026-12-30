---
name: practice-odin
description: 'Use when writing, reviewing, or refactoring Odin code, or settling a design question about allocators, error handling, #soa layouts, or tests. Not for other languages or repository and CI setup.'
---

# Odin practice

Grounded against Odin `dev-2026-12` (2026-12-12). Check `odin version`, `ols.json`, `odinfmt.json`, build scripts (`Makefile`, `justfile`, `build.sh`, `build.bat`), CI, and file tags (`#+build`, `#+feature`, `#+vet`) first—never raise pins, alter `-collection` paths, or emit newer APIs unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Directory files share one `package` (`odin run main.odin -file` for single files); prefer `foo_linux.odin` suffixes over `#+build`; wire vendored deps via `-collection:<name>=<path>` (works on `foreign import` since `dev-2026-08`); use `-sandbox-root:<dir>` and `-path-prefix-map:<old>=<new>` (`dev-2026-12`) for confined/reproducible builds; keep `ols` `builtin/` beside `ols` or set `OLS_BUILTIN_FOLDER`.

## Picks for new code

- `odinfmt` (`-w` writes in place); `odin check -vet` over `olt`; vendored `-collection` dirs (no package manager); `core:compress/deflate` (`compress.Options`) over deprecated `zlib`/`gzip`; `core:testing` seeded loops (`ODIN_TEST_RANDOM_SEED`); `core:crypto/tls` + `cert_store` (`dev-2026-12`) and `core:nbio`; typed `enum` or `union #shared_nil` + `or_return` + `@(require_results)` (with named returns); `core:mem/virtual` `Arena` (`.Single_Thread` when unshared); `core:log` via `context.logger` (`log.error` fails tests).

## Odin changes and invariants

| Avoid (stale / wrong) | Write instead | Since |
|---|---|---|
| `os.read_entire_file(path)` `ok` / `os.Handle` / `os.Errno` / `err == 0` / `core:os/os2` or `core:os/old` | `os.read_entire_file(path, context.allocator)`; `^os.File`, `os.Error`, `err == nil`, `os.General_Error.Is_Dir`; `import "core:os"` | dev-2026-03..12 |
| Value `case runtime.Type_Info_Struct:` / `info.usings[i]` / `using` stmt / derived->`using` value assign | `case ^runtime.Type_Info_Struct:`; `info.field_flags[i]` (`.Using`, `.Subtype`, `.Soa_Split`); struct-field `using`/`#subtype` (`#+feature using-stmt` required for stmt); pass pointer or copy fields | dev-2026-02 / 12 |
| `Small_Array(N, T)` / `soa.field` as `[^]T` / parallel SOA arrays / `[dynamic]T` ptrs across `append` | `[dynamic; N]T` & `#soa[dynamic; N]T` (check `append(&buf, v) != 0`); `soa.field` is `[]T`; `#soa[N\|dynamic]T` + `#soa_split`; `core:container/xar` or `handle_map` | dev-2026-02..12 |
| `slice.sort_by` as value or `a <= b` / `zlib` & `gzip` / single-return allocating `core:bytes` | `slice.sort_by` proc group with strict `a < b` (`slice.cold_sort*` on cold paths); `deflate.{compress_zlib,decompress_gzip}`; handle `#optional_allocator_error` | dev-2026-11..12 |
| `arena.total_used` / `base64.decode` `dst` / `csv` `multiline_fields` / `ok` bools in `hex`,`hxa`,`ini`,`pem` / ignored `strconv` errors | `virtual.arena_total_used(&arena)`; strict RFC typed errors (failed `cbor` unmarshal leaves allocations to caller); check `strconv` unquote/short-write errors | dev-2026-12 |
| Vector `eta` in `linalg.refract` / `core:sys/info` globals / zero-padded byte-width `fmt` / PCG64 default / `mem.DEFAULT_PAGE_SIZE` / `vendor:libc` | Scalar `eta` (`normalize` guards zero; `big` reads never mutate); `sys/info` accessors; space-padded rune-width `fmt`; `chacha8rand`; `mem.PAGE_SIZE`; `vendor:libc-shim` | dev-2026-02..12 |
| `-define:K="v"` quote stripping / manual raw-string trim / `auto_cast` / `i++`, `while` | `-define:K=v` (quotes literal); `"""` or triple-backtick indent-normalized strings; `**x` (`expand_values`); `T(x)` / `cast(T)x`; `i += 1`, `for cond {}` | dev-2026-06..12 / always |
| Go-style proc-exit `defer` / mutating `context` in loop / `rawptr`/`uintptr`/`transmute` to silence escape/nil vet | Block-exit LIFO `defer` (post-return-capture; skipped on `assert`/`panic`); bind `context.user_ptr` before loops & set `context = runtime.default_context()` in `proc "c"`; fix flow (stack escape rejected) | dev-2026-11..12 / always |
| Unrestricted `#no_alias` / bare `union` sum type / unpaired atomics / leaked `thread.Pool` / unaligned SP `asm` / param shadow / exported helpers | `#no_alias` only on non-aliasing pointer/slice/string/dynamic/soa params; `union #no_nil` or `#shared_nil`; `-vet-atomic-access`; `thread.pool_destroy`; `asm` `#align_stack` (no `"odin"` callees); `n := n`; `#+private` / `#+private file` | dev-2026-09..12 / always |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Prefer project build scripts, else:

```sh
timeout 120 sh -c 'for f in $(find src -name "*.odin"); do odinfmt -stdin < "$f" | diff -q - "$f" >/dev/null || { echo "unformatted: $f"; exit 1; }; done'
timeout 120 odin check . -vet -vet-nil-deref -vet-uninitialized -vet-atomic-access -vet-style -vet-tabs -disallow-do -warnings-as-errors
timeout 300 odin test . -all-packages -define:ODIN_TEST_FANCY=false
timeout 300 odin test . -all-packages -sanitize:address -define:ODIN_TEST_FANCY=false && timeout 300 odin build . -debug
```

Add `-strict-style` when project CI uses it. `-sanitize:` takes one value per call (`#must_tail` can conflict with `-sanitize:address`); `ODIN_TEST_INLINE=true` runs single-threaded.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
