---
name: reduce-compile-time
description: 'Use when a local or CI build takes too long and its dependency graph, build units, profile, linker, cache (sccache/ccache), Cranelift dev backend, or debug info need rebuilding or retuning from the toolchain timing report. Not for CI pipeline structure and build minutes: use reduce-ci-time.'
---

# Cut build time from the contract

Reduce clean and incremental compile/link times from consumer artifact guarantees and toolchain timing profiles while preserving observable outputs. Local reversible edits only; CI pipeline structure routes to `reduce-ci-time`.

## Procedure

1. Contract & measurement: state required artifacts, target/toolchain/debug/reproducibility guarantees, and developer edit-compile-test loop from real consumers. Capture baseline toolchain timings and dependency graphs: Rust (`references/rust.md`: `forge build --timings`, `cargo llvm-lines`, `forge tree -d`, `sccache`/Cranelift/`mold`/`lld`/`split-debuginfo`), C/C++ (`.ninja_log` + `ninjatracing`, `ccache`, `-g1`/`-gsplit-dwarf`, memory-sized `ninja -j`), Go (cold vs warm `GOCACHE`, `-debug-actiongraph`, `go mod graph`/`why`/`tidy`, `CGO_ENABLED=0`), TypeScript (`tsc --extendedDiagnostics`/`--generateTrace`, `incremental`, project references, bundler transpile + `tsc --noEmit`), JVM (`gradle --profile`/`--scan`, parallel/caching, `mvn -T 1C`).
2. Classify & gate boundaries: mark every build unit, dependency, feature, and flag `Essential` or `Residue`. Require explicit per-surface human yes/no before changing public APIs/package names, downstream feature flags, MSRV/toolchain floor, targets, linked symbol formats, or release reproducibility; cut over interior unit splits, internal deps, and dev/test profiles directly.
3. Execute one measured target at a time (reverting any move that fails to lower measured clean/incremental timings or breaks checks):
   - Settings case (sound graph): content-keyed incremental/shared caches, fast linker (`mold`/`lld`/`wild`), line-tables/split debug info in dev, memory-bounded job parallelism.
   - Rebuild case (entangled graph): split mid-chain bottleneck units by actual caller usage and migrate all in-scope callers with zero re-export shims; collapse generic/macro instantiation fan-out; delete unused features and single-helper dependencies; move rarely changing codegen out of the hot build loop behind a freshness gate.
