---
name: practice-mojo
description: 'Use when writing, reviewing, or refactoring Mojo code, including GPU kernels, standard library calls, and Python interop, against the Mojo 1.3 toolchain. Not for MAX model serving or Python-only work.'
---

# Mojo practice

Grounded against Mojo `1.3.0` / MAX `26.8.0` (2026-12-22). Read `pixi.toml`, `pixi.lock`, `conda.recipe/recipe.yaml` (`mojo-compiler`), `uv.lock`/`requirements.txt`, and `justfile`/`Makefile` first—never raise pins unasked (keep MAX+Mojo aligned via `max-all` / `max[all]`; use `--extra-index-url https://whl.modular.com/nightly/simple/`, never `--index-url`; keep `__init__.mojo` free of top-level code). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `pixi` (`https://conda.modular.com/max/`) over retired `magic`; `mojo -Werror` + `mojo doc --diagnose-missing-doc-strings` (avoid `--experimental-fixit`); `TestSuite.discover_tests[__functions_in_module()]()` via `mojo run` (`mojo test` removed; pass `<=1` filter `--skip`/`--only`/`--skip-all`) + seeded `std.random` Philox/`PropTest` loops; typed `raises ParseError` structs in libraries; `mojo precompile` -> `$PREFIX/lib/mojo/<name>.mojoc` via `rattler-build` (40-char `source.rev`, `pin_compatible('mojo-compiler')`; `.mojopkg` removed); `std.benchmark.run()` and `max` (`TileTensor`, `max.gpu.host.default_accelerator`; GPU APIs left `std` in `26.5`).

## Mojo 1.0 -> 1.3 changes & memory/SIMD rules

| Area | Stale / wrong | Current (Mojo 1.3) |
|---|---|---|
| Decls, args & traits | `fn`; `alias`; `@parameter if/for` or `@parameter` closures; branch-scoped `var`; `let`; `borrowed`/`read`/`inout`/`owned` args; `__copyinit__`/`__moveinit__`/`__del__`; `@value`/`@register_passable`; `Stringable`/`__str__`; `escaping`/`capturing`/`@__copy_capture`; `constrained(...)`; `where (c, "m")`; `()` type | `def`; `comptime X = ...` & `comptime if/for/assert/match`; `{}` closure captures (`thin` for comptime fn params); pre-branch `var` (`imm`/`mut`/`out`/`deinit` soft keywords forbidden as param names; `:=` mutates pre-declared vars only); `imm`, `mut`, `var`, `out self`; `__init__(out self, *, copy: Self)` / `deinit move: Self` & `__deinit__`; `@fieldwise_init` + explicit traits (`Self.T`, `.copy()` or `^` when non-`ImplicitlyCopyable`), `RegisterPassable`, `Writable`/`write_to`, `struct H(not Trait):`, `where c else "m"`, `Tuple[]` (avoid private `__async`) |
| `Optional`, strings & stdlib | `case .Some(x)`/`.None` or `.value()`; `s.find(x) == -1` / `if s.find(x):`; `Int.MAX`/`Ordering.SEQUENTIAL`; `s[i]`/`s[0:n]`/`len(s)`/`String.isspace()`/`MutStringSpan`; `collections` / `std.hashlib`; `big_endian=True` / `is_big_endian()`; `v.reduce[add]()` / `consume_elements[h]()` | `case .some(x)`/`.none` (`match` compares via `case == W:` or `.enum_case:`) or `.or_else(d)`; `x in s` or `if case .some(i) = s.find(x):` (`find` returns `Optional[Int]`!); lowercase `Int.max`/`Ordering.sequential`; `s[byte=i]`, `s.byte_length()`/`count_codepoints()`, `is_ascii_whitespace()`, immutable `StringSpan` (`String(...)` to own), `t"x={x}"`; `std.collections`, `std.hash.hash_bytes`; `endian=.big` & `Endian.native() == .big`; value-passed `v.reduce(add)` & `consume_elements(h)` |
| Memory, pointers & SIMD | `DynamicVector` / `InlineArray` / unannotated `[1,2,3]` as `List` / `List[Int](1,2,3)`; `UnsafePointer` / `AnyOrigin` / using spans after mutating owner; scope-end lifetime assumption; implicit numeric casts / hard-coded `32` warp | `List[T](length=n, fill=0)` & fixed `Array[T, N]`; `std.memory.{Layout,alloc,dealloc}` linear `Allocation` consumed via `dealloc(a^)` (`Dict` yields `entry.key`); non-null `ImmPointer[T, _]` / `MutPointer[T, _]` (`Optional[Pointer[...]]`; re-borrow spans after owner mutation; GPU `enqueue_function` entry points alone use `{Imm,Mut}UnsafeUntrackedOrigin`); keep async buffers alive past ASAP destruction with `_ = buf^`; explicit `Float32(n)`, `SIMD[.float32, 4]`, `v.gt(0).select(a, b)`, `v.reduce_{add,max,min}()`, `WARP_SIZE`, `--fp-mode contract=off` when strict IEEE is required |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (run inside `pixi shell`):

```bash
timeout 120 bash -c 'tmp=$(mktemp -d) && trap "rm -rf -- \"\${tmp:?}\"" EXIT && cp -a src test "$tmp/" && mojo format -l 80 "$tmp/src" "$tmp/test" && diff -ru src "$tmp/src" && diff -ru test "$tmp/test"'
timeout 300 mojo precompile src/<package> -o /tmp/<package>.mojoc -Werror
timeout 300 mojo doc --diagnose-missing-doc-strings -Werror -o /dev/null src/<package>
timeout 300 mojo run -I src test/test_<module>.mojo --skip-all && timeout 600 mojo run -I src test/test_<module>.mojo
timeout 900 mojo build --sanitize address -g src/main.mojo -o /tmp/app
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
