---
name: practice-haskell
description: 'Use when writing, reviewing, or refactoring Haskell code with GHC and Cabal, and when settling picks for formatting, linting, testing, errors, or libraries. Not for other languages, nor for toolchain installation scripts.'
---

# Haskell practice

Grounded against GHC `9.14.2` (`base` `4.22.1.0`) and `cabal-install` `3.18.2.0` (2026-12-22). Read `<name>.cabal` (`cabal-version`, `build-depends`, `default-extensions`, `ghc-options`), `cabal.project*`, `hie.yaml`, and `fourmolu.yaml`/`.ormolu` first—never raise pins unasked. Declare extensions and `-Wall -Wcompat` in `.cabal` / module `LANGUAGE` pragmas (not CLI-only) so Fourmolu and GHC agree; commit `cabal.project.freeze` for executables only. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks and toolchain traps

- Picks: `cabal-install >= 3.18` (required for `-jsem` `semaphore-compat` v2 on GHC `9.14.2`/`9.12.5`) over `Stack`; `Fourmolu` (LF-only, exits `100` on drift) over `Ormolu`; `HLint`; `Hspec` (bundles QuickCheck + parallel discovery) over `Tasty`.
- Traps: invoke `cabal build all` and `cabal test all:tests` (bare `cabal test` fails with `Cabal-7134` at multi-package roots and runs from package dir vs `cabal run` from CWD); if an older `9.14.x` miscompiles strict fields/specialiser/CorePrep, test on `9.14.2` before blaming source.

## GHC 9.12 -> 9.14 & Cabal 3.18 changes

| Stale | Current | Since |
|---|---|---|
| Unannotated `Nat -> Type` kinds; pattern `@t` without `TypeAbstractions`; `setField :: r -> a -> r`; silent partial record selectors | `DataKinds` required (error in 9.14.1); `TypeAbstractions`; value-first `setField :: forall fld a r. a -> r -> r`; total selectors (`-Wincomplete-record-selectors` in `-Wall`) | 9.14.1 |
| Multi-type `SPECIALISE` / identifier-only `SPECIALISE`; `++` multiline blocks; silent LHS equality `RULES`; `static` over nested `let`; `pattern` import/export; dummy type params | One type per `SPECIALISE` + expression `SPECIALISE f @Int False` (9.14.1); `MultilineStrings` `"""` & wildcard `type Const a _ = a` (9.12.1); avoid `-Wunusable-unpack-pragmas`, `-Wrule-lhs-equalities`, nested-`let` `static` (9.14.2), and `-Wpattern-namespace-specifier` | 9.12..9.14.2 |
| `GHC.Pack`, `GHC.{TypeNats,TypeLits,ExecutionStack}.Internal`, `GHC.Exts` heap internals, `GHC.Desugar`; `length xs < n`; `NonEmpty`-only `inits1`/`tails1`; unlawful `Ord` `sort`; partial `head`/`tail`; `cabal run -- app` | Removed/deprecated internals; `Data.List.{compareLength,inits1,tails1}` & lawful-`Ord` `sort` (9.12.1); `rethrowIO`/`catchNoPropagate`/`tryWithContext` + automatic exception-context propagation (9.12.1 / 9.14.2); total list functions (`x-partial` since 9.8); `cabal run app -- arg` (Cabal 3.18) | 9.8..9.14.2 / Cabal 3.18 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (add `timeout 300 cabal check` when editing `.cabal`):

```sh
timeout 300 fourmolu --mode check app src test && timeout 300 hlint app src test
timeout 600 cabal build all && timeout 600 cabal test all:tests
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
