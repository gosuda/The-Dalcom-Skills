---
name: c-hardening-baseline
description: 'Use when C code is written or audited and needs a pure-C baseline: standard, undefined behavior, integer and buffer safety, sanitizers, fuzzing, build flags. Not for C++.'
disable-model-invocation: true
---

# C hardening baseline

Emit a read-only pure-C hardening policy and `file:line` audit report in chat (mutating zero source/build files and stripping any C++ RAII/smart-pointer/container prescriptions into a `Dropped prescriptions` section; list C++ files in the tree as out of scope). Require determinable compiler vendor/version (e.g., GCC 16.2, Clang 23.1.0) and `-std=` standard; halt and name missing evidence if undetermined.

## 1. Standard, UB catalog, and offensive boundary/buffer rules

- Pin `-std=c23` (ISO/IEC 9899:2024; fallback `-std=c17`, listing lost C23 controls `<stdckdint.h>` -> `__builtin_*_overflow`, `static_assert` -> `_Static_assert`, `nullptr`, `[[nodiscard]]`; avoid `gnu*` unless documented).
- Flag UB with `file:line` + trapping sanitizer: signed overflow (`INT_MAX + 1`), OOB access/one-past-end deref, uninitialized locals, null/misaligned/dangling deref, strict-aliasing punning (use `memcpy`/union), `<stdatomic.h>`/mutex-free data races, width/negative shifts, `const` mutation, bad function-pointer casts, side-effect-free infinite loops.
- Boundary parsing and fail-fast checks: validate untrusted wire/file lengths and ranges at the boundary with explicit `if (...) return/abort` checks (never `assert`, which `-DNDEBUG` strips in release; reserve `assert` strictly for internal invariants). Use `size_t` (guarding `b <= a` before unsigned `a - b`), `ckd_add/sub/mul` (`__builtin_*_overflow` on C17) before allocation/copy sizes, temporary pointers on `realloc`, single-exit `goto cleanup` pairing every `malloc`/`fopen` with `free`/`fclose`, literal format strings (`-Wformat=2 -Werror=format-security`), `getrandom(2)`/`arc4random_buf` for secrets, `explicit_bzero`/`memset_s` secret wipes, `realpath` + `openat(..., O_NOFOLLOW)` fd operations, and constant-time MAC comparisons. Replace banned APIs (`gets`, `strcpy`, `strcat`, `sprintf`, `vsprintf`, `scanf("%s")`, `system`, `popen`, `strtok`, input-sized `alloca`/VLAs, `atoi`/`atol`).

## 2. Compiler flags, sanitizer/fuzz CI matrix, and grep audit

Recommend only flags accepted by the pinned compiler (omitting and naming rejected flags; missing flags on network/setuid binaries is `HIGH`):
- Shared GCC 16.2 / Clang 23.1.0: `-Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Wcast-align -Wnull-dereference -Wdouble-promotion -Wimplicit-fallthrough -Wformat=2 -Wvla` (`-Werror` in CI), `-O2 -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fstack-clash-protection -fstrict-flex-arrays=3 -ftrivial-auto-var-init=zero`, x86-64 `-fcf-protection=full`, `-fPIE -pie -Wl,-z,relro,-z,now,-z,noexecstack` (`-Wl,-z,nodlopen` when non-dlopened), `-g` + split debug, `-ffile-prefix-map=<src>=.` + `SOURCE_DATE_EPOCH`.
- GCC-only: `-Wshift-overflow=2 -Wbidi-chars=any -Wtrampolines`, `-fhardened`, `-fzero-init-padding-bits=all`.
- CI matrix (never production): (1) `-fsanitize=address,undefined -fno-sanitize-recover=all -fsanitize-address-use-after-scope` (`ASAN_OPTIONS=detect_leaks=1:strict_string_checks=1`, `UBSAN_OPTIONS=print_stacktrace=1`; Clang `-fsanitize=integer`; Valgrind Memcheck fallback noting missed stack/global OOB); (2) threaded `-fsanitize=thread`; (3) untrusted-input fuzzing via AFL++ v5.03c (or existing Clang `-fsanitize=fuzzer`) + ASan/UBSan + committed seed/regression corpora; (4) `.clang-tidy` (`bugprone-*`, `cert-*`, `clang-analyzer-*`, `misc-*`, `performance-*`, `portability-*`), GCC `-fanalyzer`, `clang-format --dry-run --Werror`, pinned lockfile + SBOM.

Scan `*.c`/`*.h` for banned calls, `alloca`/VLAs, non-literal format strings, unchecked `malloc`/`realloc` size math, `access`/`stat` TOCTOU, `rand`/`srand`, secret `memcmp`, unchecked `malloc`, and missing build/CI hardening, then emit `C standard`, `UB catalog`, `Integer/buffer violations`, `Hardening flags`, `Sanitizer/fuzzing matrix`, `Audit findings` (`CRITICAL` first), and `Dropped prescriptions`.
