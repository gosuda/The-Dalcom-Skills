---
name: practice-dart
description: 'Use when writing, reviewing, or refactoring Dart code such as CLIs, servers, packages, and SDK upgrades. Not for Flutter widget trees or store deployment.'
---

# Dart practice

Grounded against Dart SDK `3.14.3`, `package:test` `1.34.0`, `very_good_analysis` `11.1.0`, and `package:http` `1.7.0` (2026-12-12). Read `pubspec.yaml` (`environment.sdk` gates available syntax) and `analysis_options.yaml` first—never raise SDK/package constraints or run `dart migrate` unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `very_good_analysis` `11.1.0` (requires SDK `^3.14.0`; enables `strict-inference`, `strict-casts`, `strict-raw-types`, equivalent to `no_dynamic_casts`/`no_raw_types` lints); `package:kiri_check` over unmaintained `glados`; exhaustive `sealed` failure hierarchies + `on` clauses over `dartz`; `package:http` over `dio`.

## Dart 3.10 -> 3.14 changes

| Stale | Current | Since |
|---|---|---|
| `void f(final int x)` / in-body `C(final int x)`; manual field-copy ctors; nullable positional sentinels; redundant type names at construction | `final`/`var` reserved for primary-constructor declaring params `class C(final int x);` (`use_declaring_parameters`, requires SDK `>=3.13`); private named params `this._field` (`_` omitted by caller, 3.12); context dot shorthands (3.10) | 3.10..3.13 |
| `Future.value(42)` on non-Future values; callback-less `Future.delayed`; `List`/`Map.unmodifiable`; `List<InternetAddress>` on `NetworkInterface.addresses` | `Future.syncValue(42)` (`future_sync_value` lint in 3.14; keep `Future.sync` if callback throws); `Future.pause`; `List.unmodifiableOf`/`Map.unmodifiableOf` (preserves element types); `List<InterfaceAddress>` | 3.10..3.14 |
| `dart:js_util` / `package:js`; `x is JSType`; `allowInterop` / `JSExportedDartFunction` | `dart:js_interop` (compile error on `dart2wasm` since 3.11), `x.isA<JSObject>()` + boundary parsing, `Function.toJS` / `toJSCaptureThis` | 3.10..3.12 |
| SIMD `toString` lane-dump asserts or pre-IEEE `min`/`max`; relative `Process.start` executable on macOS; invoking VM binary directly | `Float32x4`/`Int32x4`/`Float64x2` print `V128` with IEEE 754 NaN `min`/`max` (3.14); absolute path in macOS `Process.start` (parent `PATH` now resolves relative names, 3.14); `dart run` (3.10) | 3.10 / 3.14 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts:

```sh
timeout 300 dart analyze && timeout 120 dart format -o none --set-exit-if-changed . && timeout 600 dart test
```

## References

Load `references/{common-failures,security,concurrency,performance,testing}.md` as needed.
