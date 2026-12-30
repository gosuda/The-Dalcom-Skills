---
name: practice-lean
description: 'Use when writing, reviewing, or refactoring Lean 4 definitions, proofs, tactics, and Lake packages. Not for checking a TLA+ model with TLC or Apalache.'
---

# Lean practice

Grounded against Lean `4.37.1` (2026-12-22). Read `lean-toolchain`, `lakefile.toml`/`lakefile.lean`, `lake-manifest.json`, and module headers (`import`/`open`) first; verify lemma names and projections on the pinned toolchain (`references/practices.md`) and never raise pins unasked (`lake +<ver>` only when explicitly requested). Split large proofs across modules under explicit heartbeat and command timeouts. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `leanfmt` `v1.0.7` (`lake exe fmt --check -r <Pkg>`); `lake check --paranoid` (replays kernel + `lean4lean`/`nanoda`/`con-leche`/`con-ron`, rejecting non-standard axioms); `#guard_msgs` library test driver via `lake test`; `decide` and `bv_decide` over `native_decide` (`native_decide` emits `_native` axioms rejected by `lake check`); `grind` then `lia [facts]`; plain postcondition `theorem` over `def` instead of experimental `vcgen` or deprecated `mvcgen`.

## Lean 4.34.0 -> 4.37.1 changes

| Stale | Current | Since |
|---|---|---|
| `mvcgen`/`mvcgen?`, `Std.Do` (`mintro`, `mspec`), `def` contracts (`requires`/`ensures`/`given`/`throws`), `⦃ P ⦄ c ⦃ v, Q ⦄` | Plain `theorem` over `def` (contracts without `throws` assert no-throw + warn); `⦃ P ⦄ c ⦃ fun v => Q ⦄` | 4.34..4.36 |
| Inductive `Decidable.isTrue h`; bare `constructor` on multi-ctor goals; `rwa [h] at h'` fallback or multi-target `rwa` | `decidable_of_bool` / `decidable_of_iff`; `left`/`right`/`constructor!`; `rw [h] at h'; assumption` | 4.35 |
| `have h := f x; lia`; `Lean.Grind.ToInt`; `bv_decide` alone with opaque `f`; old `@[bv_normalize]`; `grind`/`grobner (splits := n)` | `lia [f x]` / `grobner [f x]` / `grind [f x]`; `[grind hom]` / `[grind hom_pred]`; `grind =>` then `bv_decide` or `bv_decide +uf`; `Sym.simp` shape; `branches := 0` (or `branches := m`, counting total branches not depth) | 4.34..4.37 |
| `(d)if_pos`/`_neg`; `Nat.div_eq`/`mod_eq`; `Bool.{and',or',not'}`, `eq_false_of_ne_true`, `letFun`; `Lean.reduceBool`/`reduceNat`/`ofReduceBool`/`trustCompiler` | `(d)ite_eq_left`/`_right`; `Nat.{div,mod}_eq_ite`; `Bool.{and,or,not}`, `Bool.eq_false_of_ne_true`, `have`; `decide`/`bv_decide` (or `Lean.Meta.nativeEqTrue` in metaprograms) | 4.34..4.35 |
| `withPtrEq` on type-bearing values; reducible `String.toList` / `<` char-order unfold; `Float` `min`/`max` ignoring `NaN`; duplicate-key `Json.parse`; `simp [← simproc]` | `withPtrEqUnsafe` (after proving no types); `String.toList` lemmas & `String.toList_lt_toList_iff` (UTF-8 byte order); `Float.{minimum,maximum}Number`; deduped JSON; `simp [simproc]` | 4.34..4.36 |
| `leanArts` facet; manual nested-inductive `List.{map,any,all}` termination; dateless `@[deprecated]`; Mathlib `recall`; `b ^ e % m`; tabs in Verso docs | `elabArts` / `irArts`; structural recursion; `@[deprecated new (since := "YYYY-MM-DD")]`; core `recall`/`recall?`; `Nat.powMod b e m`; spaces in Verso docstrings | 4.31..4.36 |
| `lake cache put-staged` without `--rev`; `lake lint --code-quality` gate; missed env linters; `IO.Process.spawn` exit `255`; outer `mut` assign in `finally` | `--rev=<rev>`; `lake lint --builtin-only` / `lake build --wfail`; `lake shake --add-downstream <mod>`; catch `IO` error from `spawn`; move `mut` assignment after `try` | 4.34..4.37 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts:

```sh
timeout 900 lake build --wfail && timeout 120 lake lint --builtin-only
timeout 600 lake test && timeout 600 lake check --paranoid && timeout 300 lake shake
```

- Add `--fail-fast` (`4.35+`) to stop on first failing module; run `timeout 120 lake exe fmt --check -r <Pkg>` only when `leanfmt` is configured; omit `lake shake --fix` unless import edits are requested.
- `lake check --paranoid` allows only `propext`, `Quot.sound`, and `Classical.choice` (`sorry` -> `sorryAx`, `native_decide` -> `*_native`; inspect with `#print axioms <name>`).
- Lean/Lake `4.37.1` ships no line-coverage tool: under `proof-driven`, report explicitly that no Lean coverage command exists (exit `14` outcome) rather than inventing percentages.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
