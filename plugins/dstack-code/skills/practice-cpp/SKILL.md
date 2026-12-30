---
name: practice-cpp
description: 'Use when writing, reviewing, or refactoring C++ code, or when settling C++ design, ownership, error handling, test, or toolchain choices. Not for C code or for build scripts in other languages.'
---

# C++ practice

Grounded against GCC `16.2`, Clang `23.1.7`, MSVC `14.52`, and CMake `4.5.1` (2026-12-12). Read `CMakeLists.txt`, `CMakePresets.json` (checked in; never commit `CMakeUserPresets.json`), `vcpkg.json` (`builtin-baseline`), `.clang-format`, `.clang-tidy`, and toolchain files first—never raise dialect/compiler pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Build/gate invariants: set `CMAKE_EXPORT_COMPILE_COMMANDS=ON` (Ninja/Makefile) for `clang-tidy -p`; set `CMAKE_CXX_SCAN_FOR_MODULES=0` when unused; enable `bugprone-*`, `modernize-*`, `performance-*`, `cppcoreguidelines-*` in `.clang-tidy`; compile with `-Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Werror` (GCC/Clang) or `/W4 /WX /permissive-` (MSVC); run sanitizers via `clang++ -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer` (link with `clang++`; `vptr` is opt-in and incompatible with `-fno-rtti` or `-fsanitize-trap=vptr`).

## Picks for new code

- FuzzTest (unified unit + Clang/Linux fuzz target) over unmaintained RapidCheck; `vcpkg` manifest mode (`builtin-baseline`) over Conan 2/vendoring; Abseil LTS (Aug 2026) before Boost where `std` lacks coverage.

## C++20 -> C++23/26 portability matrix

| Stale | Current & feature-macro gates | Since |
|---|---|---|
| Implicit compiler `-std`; `/std:c++23preview`; unguarded `import std;` | Explicit `-std=c++23` / `/std:c++23` (MSVC 14.52+; 14.43..14.51 used preview); avoid `import std;` unless proven across Clang `>=18.1.2`, MSVC `>=14.36`, GCC `>=15` (`>=16` macOS) on Ninja (CMake 4.5) | C++23 / CMake 4.5 |
| Assuming all C++23 headers exist; `register`, `-fconcepts-ts`, `std::bind`, `std::strstream` | Gate `<generator>`, `<spanstream>`, `std::move_only_function`, `<stacktrace>` on `__cpp_lib_*` (Apple Clang versions mislead); use C++20 concepts, lambdas, `std::spanstream` | C++20 / C++23 |
| Ungated `std::print` / `std::format`; manual thread stop flags; loops/ptr+len grids/manual expected | Gate `__cpp_lib_print` (GCC 14, libc++ 18, MSVC 19.37; fallback `{fmt}` `12.2.1`) & `__cpp_lib_format`; `std::jthread` + `stop_token` (libc++ 20 full); `__cpp_lib_ranges_to_container` (GCC 15, libc++ 17, MSVC 19.34), `__cpp_lib_ranges_join_with` (libc++ 21), `__cpp_lib_mdspan` (GCC 16, libc++ 18, MSVC 19.39), monadic `std::expected` (`__cpp_lib_expected >= 202211L`) | C++20 / C++23 |
| Duplicate `const`/non-`const` overloads; stateful-only `operator()`; runtime `if consteval`; `__FILE__`/`__LINE__`; unsynced shared reads | Deduced `this` (`__cpp_explicit_this_parameter`: GCC 14, Clang 18, MSVC 19.43); `static operator()`/`operator[]`; `consteval` & `if consteval`; `std::source_location`; `std::atomic_ref` (`__cpp_lib_atomic_ref`, libc++ 19) | C++20 / C++23 |
| `<flat_map>`/`<flat_set>` on MSVC 14.50; MSVC `constexpr <cmath>`; C++26 contracts/reflection | `<flat_map>` needs GCC 15, libc++ 20, MSVC `>=14.51`; MSVC 14.52 `/Zc:cmath`; `std::formatter<path>` gated on `__cpp_lib_format_path` (GCC 16); never use non-final C++26 contracts/reflection (`-freflection`) in portable code | MSVC 14.51..52 / C++26 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (keep `--Werror` on `clang-format --dry-run` and `--warnings-as-errors='*'` on `clang-tidy`):

```sh
timeout 120 clang-format --dry-run --Werror <files>
timeout 300 cmake --preset <name> && timeout 900 cmake --build --preset <name>
timeout 300 clang-tidy -p <build-dir> --warnings-as-errors='*' <files>
timeout 600 ctest --preset <name> --output-on-failure --timeout 300
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
