---
name: practice-swift
description: 'Use when writing, reviewing, or refactoring Swift code, configuring Swift packages, or adopting Swift 6 concurrency and value types. Not for Objective-C code or SwiftUI visual layout design.'
---

# Swift practice

Grounded against Swift `6.4.3` (2026-12-12). Read `Package.swift` (`swift-tools-version`, `swiftLanguageModes`, `swiftSettings`), `.swift-version`, `.swift-format`, and `.swiftlint.yml` first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `swiftly`; bundled `swift format` + `swift format lint --strict` (+ `SwiftLint` when `.swiftlint.yml` exists); Swift Testing (`import Testing`, `@Test`, `#expect`, `#require`, `@Test(arguments:)`) over XCTest and unmaintained `SwiftCheck`; typed `throws(MyError)` at module boundaries; `swift-subprocess` `1.0` (`import Subprocess`, scoped `run(...)`) over `Foundation.Process`.

## Swift 6.0 -> 6.4 changes

| Stale | Current | Since |
|---|---|---|
| Implicit background hop on `nonisolated async`; `UnsafeBufferPointer` views; tuple/heap fixed buffers; stringly `NotificationCenter`; manual `withObservationTracking` | `-default-isolation MainActor` (`NonisolatedNonsendingByDefault`) + `@concurrent` for thread-pool hops; `Span`/`RawSpan` (6.4 safe loads + C++ `std::span` bridge); `InlineArray<N, T>` / `[N of T]`; typed `MainActorMessage`/`AsyncMessage`; `Observations` async sequence | 6.2..6.4 |
| `@_cdecl`; file typealiases for module collisions; `(some P)?` / `(any P)?`; sync-only `defer` & cancellation-aborted cleanup | `@c` / `@c @implementation` & `ModuleA::Symbol` (`Swift::Task`, 6.3); `some P?` / `any P?` (SE-0521); `await` inside `defer` (SE-0493) + `await withTaskCancellationShield { ... }` (SE-0504) | 6.3 / 6.4 |
| Copying loops or class-wrapped `~Copyable`; consuming `Optional` to inspect `~Copyable`; `withUnsafeTemporaryAllocation`; `-Xswiftc` warning hacks | `Iterable` borrowing loops, `UniqueBox`/`UniqueArray`/`Ref`/`MutableRef`, non-consuming `Optional` access (SE-0532), `withTemporaryAllocation` (`OutputSpan`/`OutputRawSpan`, SE-0524); `@diagnose` (SE-0522) + `swiftSettings: [.treatAllWarnings(as: .error), .treatWarning("DeprecatedDeclaration", as: .warning)]` (`.treatWarning("EmbeddedRestrictions", as: .warning)` for Embedded) | 6.2 / 6.4 |
| `XCTestCase` / string-titled `@Test("...") func f()`; untestable `fatalError`; console dumps; early `return` to skip param case; wholesale XCTest rewrite; external SBOMs | Backticked ``@Test func `...`()``, `#expect(processExitsWith:)`, `Attachment` (`Transferable` in 6.4), `try Test.cancel()`, `Issue.record(..., severity: .warning)`, mixed `XCTAssert`/`#expect` migration (ST-0021) + test repetition (ST-0024); default Swift Build engine + native SwiftPM SPDX/CycloneDX SBOMs (SE-0509) + `swift package show-traits` | 6.2..6.4 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`swift format format --in-place` mutates files; run `swiftlint` only when `.swiftlint.yml` exists):

```sh
timeout 300 swift format lint --strict --recursive Sources Tests
timeout 120 swiftlint lint --strict
timeout 900 swift build && timeout 900 swift test --parallel
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
