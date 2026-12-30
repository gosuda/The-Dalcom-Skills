---
name: tasty-abstraction
description: 'Use when designing a single shallow abstraction boundary that collapses raw concepts while preserving escape hatches and documenting leaks, or classifying existing wrappers in chat as useful, bad, busy, or unclassified. Read-only; not for implementation.'
---

# Tasty abstraction

Read-only chat specification or wrapper audit; mutate zero files. Run only the requested branch (`design` or `classify`).

## Design branch
Require target problem, raw surface, and raw failure modes (stop if missing or trivial). Propose one boundary that: (1) collapses >=2 raw concepts into one operation, (2) preserves every raw escape hatch as a direct pass-through or named seam override, and (3) invents zero concepts absent from the raw domain (stop and name the fatal leak if impossible). Output: boundary name/signature, raw-vs-collapsed concept table, escape-hatch map, explicit leak trade-off inventory, and usage/bypass contract.

## Classify branch
Require an explicit wrapper list or enumerable scope plus immediate caller and wrapped raw operation (mark unknowable raw targets `unclassified`). Write raw vs cooked caller code for the exact same task, classify each as `useful` (fewer concepts/ceremony/fault points), `bad` (harder/more indirection than inline), `busy` (relocates complexity with zero net reduction), or `unclassified`, and recommend keeping **at most one** shallow winner overall—the single largest `useful` gain across the set (or none).
