---
name: zeroize-audit
description: 'Use when auditing C, C++, or Rust secret-handling code to verify zeroization survives compiler optimization. Not for test vectors.'
---

# Zeroize audit

Verify that secret-wiping code (`memset`, `explicit_bzero`, `SecureZeroMemory`, `zeroize`/`Zeroize`) in C, C++, and Rust survives production optimization (`-O2`/`-O3`), keeping the target repository strictly read-only and writing all IR/MIR/asm dumps, UB-free PoCs, `findings.json`, and `final-report.md` inside one dedicated temp audit directory (delete temp dir to roll back; halt `missing-build-context` immediately if `compile_commands.json` or `Cargo.toml` is missing/unparseable).

## Optimizer artifact audit and UB-free residue PoCs

1. Locate all secret/key/password/token/PII paths, crypto ops, and wipe sites (`file:line-range`). Emit production-flag artifacts into the temp dir (`-emit-llvm -S` from `compile_commands.json` for C/C++, `--emit=mir` + `--emit=asm` for Rust; log exact flags/opt-level and record uncompilable units as coverage gaps without touching target source).
2. Check every artifact across all six questions: (1) wipe stores survive in optimized output, (2) dead-store elimination vs `-O0`, (3) register-to-stack secret spills left unzeroed on return, (4) heap zeroing before `free`/deallocator, (5) partial branch/error-path skips, and (6) unzeroed copies/moves.
3. Build a UB-free PoC per finding reading still-owned stack/heap memory before deallocation/reuse (preserving `.C` vs `.c` case and omitting unreadable snippets cleanly; mark UB-requiring or uncompilable PoCs `unsupported` and runtime errors `failure` with downgraded confidence, quoting ambiguous evidence as `uncertain`). Emit `findings.json` (`id`, `severity`, `file`, `line range`, `description`, `evidence class`, `confidence`, `PoC status`, `coverage gap`, `recommendation`) and `final-report.md`.
