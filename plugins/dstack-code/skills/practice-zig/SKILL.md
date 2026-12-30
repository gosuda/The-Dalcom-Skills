---
name: practice-zig
description: 'Use when writing, reviewing, or refactoring Zig code against the current stable toolchain. Not for C or C++ sources.'
---

# Zig practice

Grounded against Zig `0.17.1` (2026-12-12). Check `zig version`, `build.zig`, `build.zig.zon` (`.minimum_zig_version`; never hand-edit `.fingerprint`), and `src/root.zig` first—never raise pins unasked. Keep ZLS on the matching Zig minor (`0.17.0` maker/configurer split broke older ZLS). Record deps via `zig fetch --save <url>` and pre-fetch offline trees via `zig build --fetch`. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `zig build` + `zig ast-check` + matching ZLS over third-party linters (`zlint`/`ziglint`/`zigvet`); `std.testing.fuzz` + `std.testing.Smith` over `minish`/`zigcheck`; `zig-clap` for CLI args; official ZSF `translate-c` package (`zig fetch --save git+https://codeberg.org/ziglang/translate-c#zig-0.17.x` -> `Translator.init`) over removed `@cImport` / deprecated `b.addTranslateC`.

## Zig 0.15 -> 0.17 changes

| Stale | Current | Since |
|---|---|---|
| `pub fn main() !void` reading globals; implicit blocking/RNG calls; `getStdOut().writer()` / `file.writer(&buf)` | `pub fn main(init: std.process.Init) !void` (`init.{gpa,arena,io}`, `init.minimal.args.iterateAllocator(gpa)`—`iterate()` fails on Windows/WASI); thread `Io` explicitly (`std.testing.io` in tests); `file.writer(io, &buf)` -> `&writer.interface` + `flush()` | 0.15 / 0.16 |
| `std.fs.{File,Dir,path,getAppDataDir}`; `dir.readFileAlloc(gpa, p, max)` | `std.Io.{File,Dir}`, `std.Io.Dir.path` (`getAppDataDir` removed); `dir.readFileAlloc(io, p, gpa, .limited(n))` | 0.16 |
| Managed `ArrayList`; `getLast`/`getLastOrNull`; `mem.indexOf` / `BoundedArray` / old `containsAtLeastScalar`; `stackFallback` / `DebugAllocator` / `ThreadSafeAllocator`; `DoublyLinkedList(T)` | Unmanaged `std.ArrayList(T) = .empty` (`deinit(gpa)`); `last()` / `lastPtr()`; `mem.find`/`findScalar`, swapped `containsAtLeastScalar(T, list, elem, min)` (`BoundedArray` removed); `BufferFirstAllocator`, `SafeAllocator`; intrusive `std.DoublyLinkedList.Node` + `@fieldParentPtr` | 0.17 |
| `errdefer \|err\|`; `@Type(...)`; `@bitCast` on `extern struct`/`union`; `void{}` / `i0`; `std.math.divCeil`; `usingnamespace` | Payload-less `errdefer` (log via `catch`); `@Int`/`@Struct`/`@Enum`/`@Union`/`@Tuple`/`@Pointer`/`@Fn`/`@EnumLiteral`; `@ptrCast` (`*align(1)`); `{}` / `u0`; `@divCeil`/`@divTrunc`/`@divFloor`/`@divExact`; explicit re-exports | 0.15..0.17 |
| `OptimizeMode.ReleaseFast`; `meta.fieldInfo`/`fieldNames`; `fmt.allocPrint`; old `zon.parse.fromSlice`; `{}` custom format; `async`/`await` keywords & `Thread.Pool`; configure-time `findProgram`; `error.SkipZigTest` halting fuzzer | `std.lang.Optimize.{debug,safe,fast,small}`; `@typeInfo`; `allocator.print`; `zon.parse.fromSlice(T, .{ .gpa, .arena, .source, .diagnostics })`; `{f}` (`{t}` tag/err, `{b64}`, `{q}`); `io.async` (`Future(T)` settled via `await`/`cancel`, `Group`, `Queue`, `Select`, `Batch`, `error.Canceled`/`io.recancel`/`io.swapCancelProtection`); `findProgramLazy`; `SkipZigTest` discards single fuzz input | 0.15..0.17 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (always bound `--fuzz=<N>`, or it runs forever and opens a web UI):

```sh
timeout 120 zig fmt --check src build.zig build.zig.zon && timeout 120 zig ast-check src/root.zig
timeout 600 zig build && timeout 600 zig build test && timeout 900 zig build test --fuzz=10K -Doptimize=fast
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
