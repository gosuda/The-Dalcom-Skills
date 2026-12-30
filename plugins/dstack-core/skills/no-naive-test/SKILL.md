---
name: no-naive-test
description: 'Use when writing, updating, or auditing tests so every test eliminates real behavioral uncertainty via an independent oracle at a public seam, rejects mock echoes and snapshot pins, and survives breaking-driven rebuilds. Not for red-green slice loops (use tests-practices) or repo-wide purge campaigns (use tests-purge-unneeded).'
---

# No naive tests

Admit only tests that rule out a concrete consumer-visible fault at a public contract seam and survive breaking-driven internal rebuilds. Local VCS-recoverable edits only.

1. Representation first: encode shape, nullability, and domain constraints in types and boundary parsers, and enforce interior invariants with fail-fast `assert`/`panic` checks. Write zero tests for type-proven wiring or polite recovery from impossible internal states.
2. Ban high-entropy test patterns: tautological implementation echoes, SUT mocks/internal call-count spies, incidental snapshot/format/log pins, redundant happy-path interior points, and mid-cutover tests against half-demolished internals.
3. Demolition survivability: bind every test strictly to confirmed consumer seams. During breaking-driven or offensive rebuilds, delete or rewrite implementation-coupled tests pinning demolished internals—never add production shims or private hooks for test access, and never weaken real contract assertions.
4. Fault discrimination: name the attacked fault and independent oracle, witness the test fail for the predicted reason on unfixed code or an isolated byte-restored fault probe (compile/setup errors and zero-test runs do not count), and confirm clean restoration plus passing rerun.
