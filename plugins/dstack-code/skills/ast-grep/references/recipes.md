# ast-grep recipes: per-language copy-paste reference

Always invoke `ast-grep` (never `sg`, which collides with Linux `shadow-utils`/`util-linux`), single-quote patterns in shell, dry-run before `-U`/`--update-all`, and use UPPERCASE meta-vars (`$A` single named node, `$$$` 0+ nodes, `$$` unnamed nodes). Note: `ast-grep` ships no built-in OCaml grammar (`tree-sitter-ocaml` requires custom registration; out of scope).

## Recipes and parser gotchas by language

- TypeScript / JavaScript (`ts`, `tsx`, `js`, `jsx` — always pass `--lang tsx` when JSX is present):
  - `console.log($$$A)` -> `logger.info($$$A)` (use YAML `regex` on method name to preserve `console.error` in `catch`).
  - `$A == $B` -> `$A === $B` (review `== null` intentional guards); `$A || $B` -> `$A ?? $B` (detection-first: diverges on `0`/`''`/`false`).
  - `var $A = $B` -> `const $A = $B` (verify zero reassignments first); `useState<string>($A)` -> `useState($A)` (`tsx`, safe when initializer fixes type); `require($A)` (wrap contextually if inside assignment/call).
- Python (`py` — trust `ast-grep run` over raw tree-sitter CST `$` dumps):
  - `print($$$A)` -> `logger.info($$$A)` (check `sep=`/`end=` kwargs).
  - `Optional[$T]` -> `$T | None`: bare subscript mis-parses; use `{ context: 'a: Optional[$T]', selector: generic_type }` (nested `Optional` needs `rewriters`).
  - `$B = lambda: $R` -> `def $B():\n    return $R` (literal newline + indent + `:`); empty `except_clause` detected via `not has` rather than literal `pass`.
- Rust (`rs`):
  - `$VAR.unwrap()` (pair with `not inside: kind: test_item`); `$VAR.clone()` (narrow with `inside`/`has`).
  - `$A.chars().enumerate()` -> `$A.char_indices()` (swap only when byte offsets are wanted); redundant `pub use $B::$C;` paired relationally with sibling `pub mod $A;`.
- Go (`go`/`golang`):
  - `if $ERR != nil { $$$BODY }` (scope with `inside`); `fmt.Println($A)` -> `log.Println($A)` via `{ context: 'func t() { fmt.Println($A) }', selector: call_expression }`.
  - Test discovery: YAML `regex: '^Test'` on `name` (`Test$_` tokenizes separately); imports: `kind: import_spec` + `has: { field: path, regex: ... }`.
- Java (`java`):
  - `System.out.println($MSG)` -> `logger.info($MSG)` (`logger` must exist in scope); typed fields via `kind: field_declaration` + `has: { field: type, regex: '^String$' }` (`$MOD` cannot match modifiers); empty `catch ($E) {}` via `not has: kind: expression_statement`.
- Kotlin (`kt`, community recipes):
  - `$EXPR!!` (`kind: postfix_expression` + `has` or `$$`); `$A?.let { $$$BODY }` (implicit `it`); `data class $NAME($$$PROPS)` (primary constructor params only).
- C & C++ (`c`, `cpp`/`cxx`/`c++`):
  - C calls `$M($$$)` require `selector: call_expression` (bare `foo(bar)` parses as `macro_type_specifier`); Yoda flip `$A == $B` -> `$B == $A` constrained with `has: { field: right, kind: number_literal }`.
  - C++ `NULL` -> `nullptr` via `kind: identifier` + `regex: '^NULL$'`; format-string guard `$PRINTF($S, $VAR)` -> `$PRINTF($S, "%s", $VAR)` when `$S` is non-literal; inheritance requires body `struct $S: $INHERITS { $$$BODY; }`; switch fall-through via relational `case_statement` `not has: break_statement` (community; review intentional fall-throughs).
