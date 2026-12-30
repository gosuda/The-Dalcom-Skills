---
name: fuzzing
description: 'Use when planning an end-to-end fuzzing program, running or triaging libFuzzer or AFL++ campaigns, generating coverage dictionaries, or bypassing checksums and validation gates blocking fuzzing coverage. Not for sanitizer flags: use sanitizers.'
---

# Fuzzing

Design deterministic fuzz harnesses, run sanitizer-instrumented libFuzzer (Clang 23.1.4) / AFL++ (`v5.03c`) / Atheris / `zig build test --fuzz` (`>=0.14.0`) campaigns, minimize corpora and crashers, clear coverage walls via dictionaries or fuzz-only guards, and wire fixed-budget CI regression gates. Local project fuzz artifacts/guards only (VCS/delete rollback; route standalone sanitizer flag questions to `sanitizers`).

Load `references/targets.md` for harness templates, flags, and OSS-Fuzz/CI layouts; `references/engine-operations.md` for C/C++ campaign execution, CMPLOG, and dictionary mining; and `references/patch-patterns.md` for `FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION` / `cfg!(fuzzing)` checksum/RNG bypasses (strictly after seeds + dictionaries plateau, rated `LOW|MEDIUM|HIGH|MITIGATED` with zero production impact).

## Harness rules, campaigns, corpus minimization, and crash triage

1. `Harness` (`int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size)`): return `0` on invalid/short inputs (never `abort`/`exit` or filter/normalize away malformed bytes), touch only `[data, data + size)`, reset all state/RNGs/clocks per call, and define no `main` under `-fsanitize=fuzzer`.
2. `Build & run`: `clang -fsanitize=fuzzer,address,undefined -fno-omit-frame-pointer -g -O1 fuzz.c sut.c -o fuzz` (`./fuzz corpus/ -max_len=65536 -timeout=10 -jobs=4 -workers=4`), or persistent-mode `__AFL_LOOP(1000)` `afl-clang-fast` + `afl-fuzz -i in -o out [-M main|-S sec] -x parser.dict -- ./prog_afl [@@]`.
3. `Corpus & obstacles`: minimize corpora (`./fuzz -merge=1 corpus_min/ corpus/ ...` or `afl-cmin`), verify coverage (`-runs=0 -print_coverage=1`), mine token dictionaries (`-dict=`), use `LLVMFuzzerCustomMutator` for checksum/length-prefixed frames, and apply `references/patch-patterns.md` only when proven necessary.
4. `Triage & CI`: reproduce and shrink every `crash-*`/`oom-*`/`timeout-*` (`-minimize_crash=1 -max_total_time=60`, `gdb --args ./fuzz crash-min`), fixing harness bugs in the harness while reporting target crashes verbatim with reproducers, and gate PRs with bounded `-max_total_time=60 -error_exitcode=1` + `known_crashes/*` replay (reserving hour+ runs for scheduled/OSS-Fuzz jobs).
