---
name: vector-forge
description: 'Use when crypto implementations and a vector harness need mutation-driven cross-implementation test vector expansion. Not for only running existing Wycheproof vectors. For general fuzzing, use fuzzing.'
---

# Vector forge

Generate minimal Wycheproof-format JSON cryptographic test vectors from surviving implementation mutants, cross-verified across `>=2` independent implementations so no vector encodes a single codebase's bug. Local working-directory vectors, colocated harnesses, JSON mutation logs, and `VECTOR_FORGE_REPORT.md` only (delete artifacts to roll back; zero remote writes).

## Baseline mutation kill rate, escapee bucketing, and differential vectors

1. Require target crypto algorithm (ECDSA, BLS12-381, Ed25519, AES-GCM, etc.), existing Wycheproof JSON vectors, and `>=1` implementation with an installed mutation runner (`cargo-mutants`, `gremlins`, `mutmut`/`pytest-gremlins`, `Stryker`, `PITest`, `Mull` for C/C++ or FFI C cores, `mutant`, `Infection`, `MuCheck`; halt `blocked: mutation-framework-absent` if missing, never manual mutation). Build/verify colocated JSON vector harnesses asserting both acceptance and rejection per test ID, and run full baseline mutation logs (`total`, `killed`, `survived`, `not covered`, `timed out`, `efficacy = killed / (killed + survived)`; halt `blocked: baseline-timeout` on unresolved timeouts).
2. Classify every survived mutant into `Missing Vector` (reachable, complexity `<=10`), `Fuzzing Target` (reachable, `>10`), `Negative Vector` (single-defect invalid input), `Edge-Case Vector` (GLV/SIMD/batch threshold), `False Positive`, or `Equivalent Mutant`, prioritized `P0` (validation/auth/equality) -> `P1` (serde flags) -> `P2` (field math) -> `P3` (optimizations).
3. Author targeted vectors across point serde, single-bit sig/pubkey/msg corruptions, hash-to-curve bounds, aggregates, error paths, `0/1/p-1/infinity` arithmetic edges, and flag combinations (giving each negative vector exactly 1 defect), and verify every vector across `>=2` independent implementations (withholding any vector whose cross-implementation disagreement remains unresolved).
4. Re-run mutation testing, compute before/after kill-rate deltas, and write new Wycheproof JSON files, harnesses, logs, and `VECTOR_FORGE_REPORT.md` (retroactive kill delta + proactive bug-class coverage).
