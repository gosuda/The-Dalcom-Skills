---
name: minimalism-driven
description: 'Use when writing or restructuring code so every helper, wrapper, config key, branch, or dependency earns its place and broken structures are replaced rather than patched. Not for measured hot-path tuning: use optimize.'
---

# Minimalism driven

Ship the smallest complete implementation that reduces real state-space entropy. Local VCS-recoverable edits in scope only; ask before breaking out-of-scope consumers, mutating stored data/history, or taking remote/paid/irreversible actions.

## Procedure

1. Bind required behavior, touched files, and acceptance criteria from request and call-site evidence (`blocked: missing contract` if unknowable).
2. Reuse existing in-tree mechanisms before adding a second form.
3. Subtract before building: delete dead code, post-boundary defensive guards, and compat shims in scope first. When touched structure is broken, replace it from its contract and migrate all in-scope callers atomically rather than patching around it.
4. Justify every retained helper, wrapper, config key, branch, or dependency in one sentence (`blocked: necessity unproven` if forced without evidence); drop anything whose removal leaves required behavior intact. Encode invariants in types, domain names, and fail-fast assertions with zero explanatory comments or single-caller flags.
5. Verify with a real behavioral check (restore pre-edit state and return `non-converged: verification failed` on red; return `blocked: scope expansion required` if out-of-scope mutation is needed).

Report changed files, one-line necessity per added surface, replaced/deleted residue, and behavioral verification output.
