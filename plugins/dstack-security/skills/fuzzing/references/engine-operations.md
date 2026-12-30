# Engine operations, dictionaries, and crash triage

Build, run, and triage coverage-guided C/C++ fuzzing on `libFuzzer` (default) or `AFL++` (multi-core/non-Clang). Require explicit user approval before installing packages (`apt install afl++ lld`) or pulling `aflplusplus/aflplusplus:stable`; reboot/security-lowering kernel tweaks are out of scope. Rollback deletes binaries, `<corpus_dir>/`/`out/`/`state/`, logs, dicts, and `crash-*` after `kill $(jobs -p)`.

## 1. Toolchain, harness contract, and builds

Harness contract (`LLVMFuzzerTestOneInput(const uint8_t *data, size_t size)`): deterministic (no `rand()`/`/dev/random`), zero `exit()`, join all threads, and reset global state per call.
- `libFuzzer` (verify `clang++ --version`): `clang++ -fsanitize=fuzzer[,address,undefined] -g -O2 -U_FORTIFY_SOURCE <harness>.cc <target>.cc -o <bin>`.
- `AFL++` (verify `afl-fuzz --version`):
  - Persistent `LLVMFuzzerTestOneInput` (no `main`): `afl-clang-fast++ -fsanitize=fuzzer -O2 harness.cc -o fuzz` (links `libAFLDriver.a`; never add a second `main` or `-DNO_MAIN=1`; `-fsanitize=fuzzer-no-link` omits driver). Enable `AFL_USE_ASAN=1` / `AFL_USE_UBSAN=1` as needed (NEVER pass `-m` with ASan's 20 TB reservation; run `<=1` ASan worker per 4-8 non-ASan workers).
  - Standalone `main` stdin/file target: `afl-clang-lto++` -> fallback `afl-clang-fast++` -> GCC-only `afl-g++-fast` (matching `gcc-<ver>-plugin-dev`; never fuzz uninstrumented binaries).

## 2. Token dictionary extraction (when stalled at magic bytes/keywords)

Touch zero source/harness/corpus files: mine exact tokens from headers (`grep -o '"[^"]*"'`), `strings ./binary`, specs, or `man` flags (never guess); write one `"token"` or `kw="value"` per line (`\`, `"`, `\xXX` escapes, `#` comments), `sort -u`, prune prose, keep lengths `<= -max_len`, wire via `-dict=./dictionary.dict` (libFuzzer / `cargo-fuzz --`), or `-x ./dictionary.dict` (AFL++), revert on parse error, and confirm gate penetration on a short probe run.

## 3. Campaign execution, crash reproduction, and minimization

- `libFuzzer`: `<bin> [-max_len=N] [-timeout=S] [-dict=f] [-close_fd_mask=3] [-fork=1 -ignore_crashes=1] [-jobs=N -workers=N] <corpus_dir>/` (progress: `INITED`, `NEW cov:`, `stat::cov:`, `exec/s:`; artifacts: `./crash-<sha1>`).
- `AFL++` (`seeds/` needs `>=1` non-empty seed; `AFL_TMPDIR=/dev/shm`, `AFL_TESTCACHE_SIZE=100`, `AFL_FAST_CAL=1` if `>10ms/exec`, bounded `AFL_EXIT_ON_TIME=3600` / `AFL_EXIT_WHEN_DONE=1`, headless `AFL_NO_UI=1`; close background stdin via `</dev/null` to prevent `SIGTTIN`, optional `AFL_LLVM_CMPLOG=1` secondary `-c0`):
  ```bash
  AFL_TMPDIR=/dev/shm AFL_FINAL_SYNC=1 AFL_TESTCACHE_SIZE=100 afl-fuzz -M primary -i seeds -o state -- ./fuzz 1>primary.log 2>primary.error </dev/null &
  AFL_TMPDIR=/dev/shm AFL_TESTCACHE_SIZE=100 afl-fuzz -S secondary01 -i seeds -o state -- ./fuzz 1>sec01.log 2>sec01.error </dev/null &
  ```
- Triage & minimize: monitor `afl-whatsup state/` + `fuzzer_stats` (`stability < 85%` = nondeterminism; `afl-plot` graphs; `state/default/{crashes,hangs}/`). Reproduce every crash directly (`<bin> ./crash-<hash>` or `./fuzz state/default/crashes/<id>`) confirming identical sanitizer/signal fault; minimize corpus via `afl-cmin -i state/default/queue -o min_corpus -- ./fuzz @@` (`-` for stdin).

## 4. Failure recovery and terminal outcomes

Classes: `no-clang`, `link-error`, `sanitizer-violation`, `hang` (raise `-timeout` or fix blocking loop), `no-coverage` (check `-runs=0`, seeds, dict), `non-reproducible` (strip RNG/uninit reads, drop `-fsanitize=fuzzer-no-link`), `corpus-exhausted` (add dict or `references/patch-patterns.md`), `afl-build-failure` (LTO -> `afl-clang-fast++`), `afl-gcc-plugin-mismatch`, `afl-low-stability` (`<85%`), `afl-low-throughput` (`<1k exec/s` -> persistent harness + `/dev/shm`), `afl-no-crashes` (enable ASan/UBSan), `afl-asan-m-flag` (drop `-m`), `afl-job-stopped` (add `</dev/null`), `afl-docker-tty` (drop `-t`). Bounded zero-crash runs return `non-converged` with final coverage and preserved artifacts.
