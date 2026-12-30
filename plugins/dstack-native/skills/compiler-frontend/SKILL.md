---
name: compiler-frontend
description: 'Use when building a lexer, Pratt or recursive-descent parser, AST, symbol table, type checker, or LLVM IR emitter for a language or DSL. Not for optimizing IR.'
---

# Compiler frontend

Implement requested compiler frontend stages (`lexer`, `parser`, `symbol table`, `type checker`, `LLVM IR emitter`) in C (`llvm-c/Core.h`, `llvm-c/Analysis.h`, LLVM 23.1.4) or Rust (`inkwell` / `llvm-sys`) from a supplied token/grammar/operator spec, proving each delivered stage on `>=1` valid program and `>=1` error-reporting program. Local frontend files only (VCS rollback).

## Stage contracts and offensive invariants

Fix delivered stages and exact stage boundary types upfront; parse untrusted source strictly at the lexer/parser boundary and assert AST/type invariants fail-fast downstream:
1. `Lexer`: hand-written state machine returning `{kind, start, length, literal}` including `TOK_EOF` (casting `unsigned char` for `isdigit`/`isalpha`), or `flex` with keyword rules ordered before identifiers. Verify exact token stream + `TOK_EOF`.
2. `Parser`: Pratt expression loop using `(lbp, rbp)` binding powers (right-associative `rbp = lbp - 1`; capture `op = p->cur.kind` BEFORE `advance(p)`), plus recursive-descent statements where every branch consumes `>=1` token or returns (eliminating infinite loops). Add panic-mode `synchronize()` on `;`, `}`, and statement-start keywords so multi-error inputs report independent diagnostics.
3. `Symbol table`: chained `Scope { symbols, parent }` (hash map once scopes exceed dozens of names): `scope_lookup` walks inner->outer (allowing shadowing); `scope_define` checks current scope only (rejecting same-scope redefinitions; fail-fast on OOM).
4. `Type checker`: AST walk resolving literals, symbol types (reporting undefined names), and operator operand compatibility (keeping Hindley-Milner constraint unification separate when requested).
5. `LLVM IR emitter`: use context-bound types (`LLVMInt32TypeInContext(ctx)`) and typed `LLVMBuildLoad2` (never removed `LLVMBuildLoad` or context-free `LLVMInt32Type()`), then assert `LLVMVerifyModule(module, LLVMReturnStatusAction, &err) == 0` on every valid test input.

Return touched files per stage, valid + negative test outputs (tokens, AST/precedence, diagnostics, `LLVMVerifyModule` pass), and any resolved grammar/type ambiguities.
