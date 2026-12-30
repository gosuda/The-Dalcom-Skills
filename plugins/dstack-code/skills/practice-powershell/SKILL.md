---
name: practice-powershell
description: 'Use when writing, reviewing, or refactoring PowerShell scripts, modules, module manifests, or Pester tests for PowerShell 7 or Windows PowerShell 5.1. Not for Bash or POSIX shell scripts, or for CI service configuration.'
---

# PowerShell practice

Grounded against PowerShell `7.7.1` (stable) and `7.6.11` (LTS), `PSScriptAnalyzer` `1.25.0`, Pester `6.3.0`, and `PSResourceGet` `1.3.1` (2026-12-12). Read `#Requires -Version`/`-PSEdition`, `.psd1` `PowerShellVersion`/`CompatiblePSEditions`, CI `pwsh`, `PSScriptAnalyzerSettings.psd1`, and Pester config first—never raise floors unasked. Target `7.6` LTS unless `7.7` is pinned (`7.4`/`7.5` EOL 2026-11-10; require `>= 7.6.11` or `>= 7.7.1` for `CVE-2026-142658`). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- Pester `6.3.0` (`New-PesterConfiguration`; supports 5.1 and 7.4+); `Install-PSResource` (`PSResourceGet` `1.3.1`) over archived `PowerShellGet` `Install-Module`; `PSScriptAnalyzer` `1.25.0` with explicit settings file + `Invoke-Formatter -Settings CodeFormatting`; `Set-StrictMode -Version 3.0` (never sliding `Latest`); `$PSNativeCommandUseErrorActionPreference = $true` + `$ErrorActionPreference = 'Stop'` on 7.4+ (keep `$LASTEXITCODE` checks if supporting 5.1).

## PowerShell 5.1 -> 7.7 & Pester 6 changes

| Area | Stale / 5.1 trap | Current (PS 7 / Pester 6) |
|---|---|---|
| Operators & concurrency | `cmd1; if ($?) { cmd2 }`; verbose null/ternary `if`; `$o?.Name` without braces; PSWorkflow `parallel` | `&&` and `\|\|` (PS 7+); `$c ? 'a' : 'b'`, `$x ?? 'd'`, `$x ??= 'd'`, `${o}?.Name` / `${a}?[0]` (braces mandatory since `?` is valid in identifiers; PS 7.1+); `ForEach-Object -Parallel` |
| Native cmds & encoding | Assuming `Stop` catches native non-zero exits or `2>&1` stderr; uniform arg quoting; UTF-16LE `>`/`Out-File` or BOM-less UTF-8 non-ASCII on 5.1 | Set `$PSNativeCommandUseErrorActionPreference = $true` (7.4+; `2>&1` skips `$Error`); `$PSNativeCommandArgumentPassing` defaults `Windows` (7.3+, legacy quoting for `cmd`/`sqlcmd`/`.bat`/`.cmd`); PS 6+ defaults BOM-less UTF-8 everywhere (use UTF-8 BOM only for non-ASCII 5.1 `.ps1`) |
| Manifests, strings & cmdlets | Wildcard/unset `FunctionsToExport`/`VariablesToExport`, missing `GUID`/`PowerShellVersion`/`CompatiblePSEditions`; assuming `New-Guid` is v4; `"a".Split('pq')` char split; `Get-WmiObject`, `*-EventLog`, `New-WebServiceProxy`, `*-Transaction`, `-UseBasicParsing`; `powershell` vs `pwsh` | Explicit export arrays + `GUID` + version/edition; `New-Guid` emits v7 in `7.7` (use `[guid]::NewGuid()` for v4); `.Split([char[]]'pq')`; `Get-CimInstance` & `Get-WinEvent` (`Import-Module -UseWindowsPowerShell` for Win-only modules; `-UseBasicParsing` no-op, `file://`/`ftp://` removed); `pwsh -NoProfile -File` (`-Command` for inline strings) |
| Pester 6 & Analyzer | Runtime code in `Describe`/`Context`, cross-file discovery state, `Assert-MockCalled`/`-Focus`/`Pending`, empty `-ForEach @()`, `$var` interpolation in test titles; CLI flags overriding `PSScriptAnalyzerSettings.psd1` | Put setup in `BeforeAll`/`BeforeEach` and data discovery in `BeforeDiscovery` (per-file discovery+run in Pester 6); `Should -Invoke` (`Should-Be`), `-Skip`, `-AllowNullOrEmptyForEach`, `<expr>` title tokens only; settings `.psd1` overrides CLI flags and silently ignores typos (`-EnableExit` exits with total violation count—prove settings loaded with a failing lint canary!) |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run per-step bounded child-process checks (`pwsh -NoProfile`, avoiding Windows `timeout.exe`):

1. `Invoke-ScriptAnalyzer -Path ./src -Recurse -Settings ./PSScriptAnalyzerSettings.psd1 -Severity Error,Warning -EnableExit` + verify a rule-breaking canary (`tests/lint/canary.ps1`) **fails** so broken `.psd1` settings cannot pass silently.
2. Diff `Invoke-Formatter -Settings CodeFormatting` output against every `*.ps1` (`-cne`).
3. `$c = New-PesterConfiguration; $c.Run.Path = './tests'; $c.Run.Exit = $true; Invoke-Pester -Configuration $c` + `Test-ModuleManifest`.
4. When claiming 5.1 support on Windows, parse files under `powershell.exe` `[System.Management.Automation.Language.Parser]::ParseFile(...)`.

## References

Load `references/{practices,security,concurrency,testing,versions-and-sources}.md` as needed.
