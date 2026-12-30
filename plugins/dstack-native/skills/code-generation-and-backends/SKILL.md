---
name: code-generation-and-backends
description: 'Use when reading llc output, tracing IR through legalization and instruction selection, or scoping a new LLVM target. Not for IR-level passes.'
---

# Code generation and backends

Trace LLVM backend compilation from `.ll`/`.bc` to machine assembly (confirmed against LLVM 23.1.4; `llc --version`) inside a named scratch directory without modifying project files (delete scratch dir to roll back; IR-level pass bugs stay out of scope). Require an explicit or build-inferred target triple and CPU features; halt on ambiguous triples, unregistered `llc` targets, or major-version bitcode mismatches (regenerating `.bc` with matching `clang`).

## Pipeline attribution and `llc` diagnosis

1. Attribute every observed instruction sequence or error to one backend stage: IR type/op legalization -> `SelectionDAGBuilder` -> `LegalizeTypes`/`LegalizeOps` -> TableGen instruction selection -> pre-RA scheduling -> register allocation -> prolog/epilog insertion -> `AsmPrinter`/MC.
2. Reproduce under identical triple, CPU (`llc -mcpu=help -mtriple=<triple>`), and attributes (`llc -mattr=help -mtriple=<triple>`):
   ```bash
   clang --target=<triple> -c -emit-llvm -O2 -o /tmp/scratch/foo.bc foo.c
   llc -mtriple=<triple> -mcpu=<cpu> -mattr=<attrs> -O2 /tmp/scratch/foo.bc -o /tmp/scratch/foo.s
   ```
   Resolve `clang` vs `llc` assembly discrepancies by aligning `-mtriple`/`-mcpu`/`-mattr` first.
3. Diagnose by class: unexpected libcalls/splits = `LegalizeTypes`/`LegalizeOps` on unsupported width/vector -> enable target feature or adjust IR; `Cannot select` fatal error -> name IR op+type and choose target legalization, `TargetLowering` custom hook, or IR rewrite; soft-float/call faults -> verify matching triple ABI (`gnueabi` vs `gnueabihf`) and float-ABI flags across linked objects; heavy stack spills = live-range register pressure -> shrink IR/source live ranges and verify spill delta.
4. Scope new backend ports across 4 parts starting from the closest in-tree target: TableGen `.td` registers/formats (`llvm-tblgen`), `TargetLowering`, `AsmPrinter`/MC relocations, and `CC_*` calling conventions/object writer.

Return owning stage, effective triple/CPU/features, `clang`-vs-`llc` parity check, concrete fix per failure, and scratch artifact paths.
