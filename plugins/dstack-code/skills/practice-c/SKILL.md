---
name: practice-c
description: 'Use when writing, reviewing, or refactoring C23 userland code or Linux kernel C, including allocation, bounds, error paths, build wiring, and tests. Not for C++ or Rust in the same tree.'
---

# C practice

Grounded against GCC `16.2`, Clang `23.1.8`, glibc `2.44`, and Linux `7.4` (2026-12-22). Read `CMakeLists.txt`, `CMakePresets.json`, `Makefile`, `meson.build`, `.clang-format`, `.clang-tidy`, `compile_commands.json`, and `conanfile.*`/`conan.lock` (or kernel `Makefile`, `Kconfig`, `.config`, `scripts/checkpatch.pl`) first—never raise pins/standards unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Pin `-std=` explicitly: GCC 15 switched default C from `gnu17` to `gnu23`. Use `-std=c23` in userland (`-std=c17` only on older compilers; `gnu*` only with a comment naming the needed GNU extension; `-std=c2y` needs Clang `>=19`). Kernel trees build at `-std=gnu11` via `Makefile` (floors: GCC `8.1`, Clang `17.0.1`, binutils `2.30`).

## Picks for new code

- Userland linter `clang-tidy -p <dir> --warnings-as-errors='*'` (`-fanalyzer` on GCC-only trees); kernel linter `make C=1` (sparse `__force` checks); Unity `2.7.0` over Check; AFL++ `5.03c` for new fuzzers (keep existing libFuzzer targets in place); CMake `4` presets + CTest (`cmake_minimum_required >= 3.5`; CMake 4 errors on `<= 3.4`); Conan `2` (`conan.lock`).

## C23, glibc & kernel C changes

| Stale | Current | Since |
|---|---|---|
| `realloc(p, 0)` (UB); `_Noreturn` + `<stdnoreturn.h>`; `#if defined(A)` chains; generated C byte-array sources; manual arbitrary bit-widths | `free(p); p = nullptr;`; `[[noreturn]]`; `#elifdef` / `#elifndef`; `#embed "data.bin"` (GCC 15, Clang 19); `(unsigned) _BitInt(N)` | C23 / GCC 14..15 |
| `memset` secret wipe before `free`; unsized `free(p)` when size is tracked; missing C23 glibc symbols; assuming `strdup`/`strndup` are POSIX-only or `strlcpy`/`strlcat` exist everywhere; `return NULL` on kernel error | `memset_explicit` (glibc 2.43) or `explicit_bzero`; `free_sized(p, n)` / `free_aligned_sized` (glibc 2.43); `-std=c23` or `_ISOC23_SOURCE` (glibc 2.40); ISO C23 `strdup`/`strndup` (`gmtime_r`/`localtime_r` stay POSIX) & `strlcpy`/`strlcat` from glibc 2.38 (`snprintf` on older); kernel `ERR_PTR(-E)` / `IS_ERR` / `PTR_ERR` (`__must_check`) | C23 / glibc 2.38..2.43 / kernel |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (keep `--Werror` on `clang-format --dry-run`; `asan` preset uses `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer`):

```sh
# Userland:
timeout 60 clang-format --dry-run --Werror src/*.c src/*.h
timeout 600 cmake --preset dev && timeout 600 cmake --build --preset dev
timeout 300 clang-tidy -p build --warnings-as-errors='*' src/*.c && timeout 300 ctest --test-dir build --output-on-failure -j 8
timeout 900 cmake --preset asan && timeout 900 cmake --build --preset asan && timeout 900 ctest --test-dir <asan-build-dir> --output-on-failure
# Bounded fuzzing (existing libFuzzer vs new AFL++):
timeout 300 ./fuzz_target -max_total_time=60 corpus/
timeout 300 afl-fuzz -V 60 -i seeds -o out -- ./fuzz_target @@ && test -s out/default/fuzzer_stats && test -d out/default/crashes && test -z "$(ls -A out/default/crashes)"
# Kernel:
timeout 600 make C=1 && timeout 60 ./scripts/checkpatch.pl --strict <patch> && timeout 600 ./tools/testing/kunit/kunit.py run --timeout=30
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
