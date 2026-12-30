---
name: practice-csharp
description: 'Use when writing, reviewing, or refactoring C# and .NET code, project files, tests, and NuGet dependencies. Not for F# or Visual Basic work, and not for web UI design.'
---

# C# practice

Grounded against .NET `11.0.1` and LTS .NET `10.0.16` (2026-12-12). Read `global.json` (SDK + `test.runner`), `*.csproj` (`TargetFramework`, `LangVersion`, `Nullable`, `AnalysisMode`), `Directory.Build.props`, `Directory.Packages.props`, `.editorconfig`, `nuget.config`, and `.config/dotnet-tools.json` first—never raise pins unasked, and never start new projects on EOL `net8.0`/`net9.0` (out of support since 2026-11-10). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- Target `net10.0` + C# 14 (LTS through 2028-11-14; C# 15 requires `net11.0` without `<LangVersion>preview</LangVersion>`); `AnalysisMode=All`, `TreatWarningsAsErrors=true`, `EnforceCodeStyleInBuild=true`, `<Nullable>enable</Nullable>` at project level (`#nullable enable` in generated files); `xunit.v3` `4.0.4` on `Microsoft.Testing.Platform` (MTP) + `FsCheck` `3.6.0`; `ErrorOr` `2.1.1` for expected failures; `dotnet package add`/`list` + `NuGetAuditMode=all`; `dotnet tool exec` / `dnx` for one-off tools.

## C# 13 -> 15 & .NET 10/11 changes

| Avoid (stale / wrong) | Write instead | Since |
|---|---|---|
| `new List<T> { ... }` / `Enumerable.Empty<T>()`; manual backing fields; `this` static extension classes; `if (x != null) x.P = v;`; `nameof(List<int>)`; typed modifier lambdas | `[.. xs, y]` / `[]`; `field` keyword (`@field` if member named `field`); `extension` blocks; `x?.P = v` (`++`/`--` still disallowed on `?.`); `nameof(List<>)`; `(s, out r) => ...` | C# 12 / 14 |
| `"\x1b"`; split partial property files; `ref struct`-hostile generics; `lock ((object)myLock)`; reading `ref` local across `await` | `"\e"`; `partial` properties; `where T : allows ref struct`; `lock (myLock)` (`System.Threading.Lock`); keep `ref` reads before `await` | C# 13 |
| Nested-loop break flags; `default` arm on closed hierarchy; class hierarchy for small sum types; escaping `Span<T>` collection expr; `with(x)` call in collection expr; identifiers `closed`/`safe` | `break outer;`/`continue outer;`; `closed` hierarchy; `union` type; `T[]` when escaping block; `@with(x)`, `@closed`, `@safe` | C# 15 (`net11.0`) |
| Analyzer traps: `span == null`/`default` (CA2265), single `stream.Read` (CA2022), loop `stackalloc` (CA2014), value `ReferenceEquals` (CA2013), `obj.Cast<Other>()` (CA2021), `MemoryManager` finalizer (CA2015), `LogInformation($"...")` (CA1873), `[Attr(nameof(this.P))]`, `null!` | `span.IsEmpty`, read loop, outer `stackalloc`, `==`, `OfType<T>()`, no finalizer, structured `LogInformation("... {Count}", count)`, `nameof(P)` (.NET 10.0.200), proper nullable types (note CA2023/CA2266 on .NET 10, CA2267 on .NET 11; pin `AnalysisLevel=10.0` to lock rule sets) | Always / .NET 10..11 |
| VSTest default or mixed VSTest+MTP solution (exit `5`); `Program.Main` scripts; permissive `System.Text.Json`; `EnableSdkContainerSupport`; interactive CLI hangs; hand-rolled `FullJoin`/memory streams | Pure MTP (`global.json` `"test": { "runner": "Microsoft.Testing.Platform" }` / `DOTNET_TEST_RUNNER`); `dotnet run app.cs` (`#:package` directives); strict `System.Text.Json` duplicate-property check (+ unions/JSONL on .NET 11); `--interactive false`; LINQ `FullJoin` & `ReadOnlyMemoryStream`/`WritableMemoryStream`/`StringStream` (.NET 11; Runtime Async built-in) | .NET 10 / 11 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`dotnet format --verify-no-changes` restores/compiles/analyzes; bare `dotnet format` mutates files):

```sh
timeout 300s dotnet format --verify-no-changes && timeout 600s dotnet build -warnaserror
timeout 600s dotnet test && timeout 300s dotnet package list --vulnerable --include-transitive
```

In MTP mode, pass `--solution`/`--project`/`--test-modules` and place runner args after `--` (`--filter-trait` for xUnit, `--filter` for MSTest). Suppress single rules via `.editorconfig` `dotnet_diagnostic.<ID>.severity = none`.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
