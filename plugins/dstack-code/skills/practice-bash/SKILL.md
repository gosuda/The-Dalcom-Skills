---
name: practice-bash
description: 'Use when writing, reviewing, or refactoring Bash or POSIX shell scripts, shell test suites, and shell helper libraries. Not for Python packaging, container image builds, or CI service configuration.'
---

# Bash practice

Grounded against Bash `5.3`, POSIX.1-2024, `shellcheck` `0.12.0`, `shfmt` `3.15.0`, and `bats-core` `1.14.0` (2026-12-12). Read shebang (`bash` vs `sh`), `.shellcheckrc`, `.editorconfig` (`language_dialect`, `indent_style`, `shellcheck.*`), `package.json`, and `bats_require_minimum_version` first—never raise pins/dialects unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- `bats-assert` + `bats-support` + `bats-file` via `bats_load_library`; `shellcheck -s sh` + `shfmt -ln=posix` on `sh` scripts (rejects `[[ ]]`, `select`, `function`).

## Bash 5.2/5.3, POSIX.1-2024, ShellCheck & Bats changes

| Area | Stale | Current | Since |
|---|---|---|---|
| Bash 5.2/5.3 | Forking `$(cmd)` when in-shell works; assuming `unset 'a[$k]'` expands `$k` or `@`/`*` cannot be assoc keys; `assoc_expand_once`; assuming `wait -n` or `jobs` leaves job table intact | `${ cmd; }` or `${\|cmd;}` (`REPLY`); `unset` takes literal subscript & `@`/`*` are valid assoc keys (5.2); `shopt -s array_expand_once`; POSIX `wait -n` prunes notified jobs/procsubs & `jobs` clears list | Bash 5.2 / 5.3 |
| Bash 5.3 builtins & vars | Second `coproc` warning; unedited `read`; manual `PATH` `source`; stdout-only `compgen`; `>4`-arg `test` quirks; bare `exit` in trap using trap `$?`; `date` timers; `command` changing decl parsing; snapshotting `printf '%q'` bytes | `MULTIPLE_COPROCS` on; `read -E`; `source -p PATH file`; `compgen -V var`; coreutils-style `test` grouping; top-level bare trap `exit` reuses pre-trap `$?`; `BASH_MONOSECONDS`, `GLOBSORT`, `BASH_TRAPSIG`; `command` keeps decl assignment parsing; avoid cross-version `%q` byte snapshots | Bash 5.3 |
| POSIX.1-2024 & ShellCheck | Flagging `$'\t'`, `test -ot/-nt/-ef`, or `set -o pipefail` in `sh`; `cmd \| grep -q` under `pipefail`; `cp -r`; `cat f \| cmd` noise | `$'\t'`, `-ot/-nt/-ef`, and `pipefail` are standard POSIX.1-2024 (SC3003/3013/3040 updated); avoid `cmd \| grep -q` masking failures (SC2337); use `cp -R` (SC2336; SC2002 off by default) | POSIX.1-2024 / SC 0.11..0.12 |
| Bats | `run a \| b`; missing floor; manual `$status` check; hung background child; unexported `setup_file` vars | `run bats_pipe a \| b` (escaped `\|`, `pipefail` default, 1.10); `bats_require_minimum_version` (1.7+); `run -N` / `run !` (1.5); close FD 3 (`cmd 3>&-`) on background daemons; `export` shared `setup_file` vars | Bats 1.5..1.14 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (pin `shellcheck` in CI; pass `-r` to `bats` only when recursive discovery is wanted):

```sh
timeout 120 shfmt -l -d . && timeout 120 shellcheck -S warning -x ./*.sh && timeout 300 bats test/
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
