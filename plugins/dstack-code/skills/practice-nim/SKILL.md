---
name: practice-nim
description: 'Use when writing, reviewing, or refactoring Nim code and toolchain setup. Not for edits to compiler internals.'
---

# Nim practice

Grounded against Nim `2.4.2` (2026-12-12; require `>= 2.2.14` for cross-origin credential stripping, `asyncnet` IP hostname verification, and `xmlMaxDepth`/`htmlMaxDepth`). Check `nim --version`, `*.nimble`, `nim.cfg`, `config.nims`, lockfile, and `tests/` first—never raise pins unasked (`nimble lock` records pins, `nimble lock --refresh` replaces deprecated `nimble upgrade`, `nimble sync` syncs dev checkouts; add `-d:ssl` only when needed). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `nimpretty` (diffed in check gates) over `nph`; `nim check --styleCheck:error` over beta `nimalyzer`; `nimble lock` over `atlas`; `results` `Result[T, E]` + `CatchableError` (let `Defect` crash; `Defect` bypasses `{.raises: [].}`); `cligen` `dispatch` over `std/parseopt`; seeded `std/random` loops in `std/unittest` (use `std/sysrand` `urandom` for secrets, never `std/random`).

## Nim 2.4 changes

| Stale | Current | Since |
|---|---|---|
| `addr s[i]` / cached `addr s[0]` / `setLen`+`addr` bulk write / `prepareMutation` | `readRawData(s, i)`, `readRawDataStable`, `copyMem(beginStore(s, newLen, start), buf, len)` + `endStore(s)`, direct COW `s[i] = c` | 2.4 |
| Separate kind enum `case s.kind`; assuming `refc` default; cyclic graphs across threads on ORC; silent cyclic imports | Branch constructor `case shape of Circle(r)` (classic case objects still valid); `--mm:orc` default (`--mm:yrc` for cross-thread cycles at ~2x cost); explicit `import b {.cyclic.}` + `--warning:ImplicitCyclicImport:on` | 2.4 |
| Unchecked `ref`-mutating pure procs; shared mutable `ref` across threads | `func` + `{.experimental: "strictFuncs".}`; pass `Isolated[T]` over `Channel[T]` + `.sendable` encapsulated containers (`unsafeIsolate` is unchecked) | 1.4 / 2.4 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (never pass `-d:danger` in verification gates):

```sh
timeout 60 nimpretty --out:/tmp/practice-nim-fmt.nim src/main.nim && diff -u src/main.nim /tmp/practice-nim-fmt.nim
timeout 120 nim check --styleCheck:error src/main.nim
timeout 300 nim c --styleCheck:error --warningAsError:Deprecated:on src/main.nim && timeout 300 nim c -r tests/tmain.nim
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
