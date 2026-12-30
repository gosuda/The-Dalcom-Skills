---
name: practice-ocaml
description: 'Use when writing, reviewing, or refactoring OCaml code, interfaces, tests, and build files. Not for Standard ML, Reason syntax, or JavaScript tooling.'
---

# OCaml practice

Grounded against OCaml `5.5.2` and `dune` `3.25.0` (2026-12-12). Read `dune-project`, `*.opam`, `.ocamlformat`, `dune`, and `dune-workspace` first—never raise pins or switches unasked (`(lang dune X.Y)` `<=` installed dune and `>= 2.0` for `@fmt`; `.ocamlformat` pins `version` + `profile`; set `(lint ...)` only with a real PPX; `opam install --deps-only --with-test .`; Eio `1.7` requires OCaml `>= 5.4.0`). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `ocamlformat` `0.30.0` (`profile = janestreet`, 90 cols); explicit `-w`/`-warn-error`/`-alert` + `dune build` (`.ml` checked against `.mli`); `opam` `2.6.1` project switch; `alcotest` `1.10.2` + `qcheck` `0.91` (`QCheck_alcotest`); `Base` `v0.17.3` / `Core` `v0.17.2` + `Core_unix`; `result` (`Result.Syntax`/`Option.Syntax` `let*`) over `Or_error` for expected failures; `eio` `1.7` (`Eio_main.run`, `Switch.run`, explicit `Eio.Stdenv` capabilities) over `Lwt`/`Async`; `Yojson.Safe` `3.0.0` non-`std` functions; `cmdliner` `2.1.2` (`Cmd.make`, `Cmd.info`, `Cmd.eval'`); `logs` `0.10.0` (`Logs_fmt`) + `Fmt` `0.11.0`.

## OCaml 5.4 -> 5.5 & ecosystem changes

| Stale | Current | Since |
|---|---|---|
| `Option.get` on fallible `None`; hand string search/replace loops; `List.split (List.map f l)`; shared `Array` for immutable data | `Option.Syntax` `let*` or `Option.value ~default`; `String.{includes,replace_first,split_first}`; `List.split_map f l`; `'a iarray` (5.4) | 5.4 / 5.5 |
| `Stdlib.compare` in `Base`; `Yojson` `Tuple`/`Variant`/`std`; abbreviated `Cmdliner` prefixes (`CMDLINER_LEGACY_PREFIXES`); `QCheck` `pfloat`/`nfloat`/`pos_float`/`neg_float`/`Gen.opt` | Explicit comparators (`List.compare String.compare`); standard `Yojson.Safe` JSON; exact `Cmdliner` option names; `QCheck` `float_pos`/`float_neg`/`Gen.option` | Base v0.17.3 / Yojson 3 / Cmdliner 2 / QCheck 0.90 |

## Verify and workspace failure diagnosis

Consent or credential-free sandbox required on untrusted checkouts. Prefer `make`/`just`/CI wrappers, else:

```sh
timeout 120s opam exec -- dune build && timeout 120s opam exec -- dune build @fmt
timeout 120s opam exec -- dune build @check && timeout 300s opam exec -- dune test --force
```

- Switch & `.cmi` alignment: run `opam exec --switch="$sw" -- dune build --root . <target>` and `eval "$(opam env --switch="$sw" --set-switch)"` for subshells/hooks (`PATH` alone misses nested `opam exec`); verify `opam switch show`, `ocamlc -vnum`, `dune --version`, `ocamlformat --version`, and `ocamllsp` match.
- Build locks, storage & promotion: serialize per build dir or pass private `--build-dir` (never delete live locks); check blocks/inodes/quota + `TMPDIR` on `ENOSPC`; target `.objs/byte/*.{cmi,cmo}` during partial migrations. `dune promote` / `--auto-promote` edits files and can exit `1`—inspect diffs, promote only reviewed paths, and re-verify clean `dune build @fmt` exit `0`.
- Test isolation: pass `--force` so Dune reruns cached aliases; register Alcotest `val cases : unit Alcotest.test_case list` modules cleanly; isolate per-test temp/HOME/XDG dirs under `Filename.get_temp_dir_name ()` with `Fun.protect` cleanup and verify twice outside Dune's sandbox.

## References

Load `references/{practices,common-failures,security,concurrency,testing}.md` as needed.
