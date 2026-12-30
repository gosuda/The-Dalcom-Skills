---
name: breaking-driven
description: 'Use when bloated or high-entropy code needs breaking-driven re-derivation from its contract, demolishing old implementations and cutting over interior and in-scope exported APIs without shims or deprecation cycles, or when the user says "this module is bloated" or "break it and rebuild". Not for untracked data or changes without VCS rollback.'
---

# Breaking-driven development

Demolish bloated, patch-layered code and re-derive it from its consumer contract to collapse reachable invalid states, synchronized copies, special-case branches, and defensive interior fallbacks. Work one VCS-tracked target at a time on a clean working tree (stop and report dirty target paths before deleting anything; zero remote pushes).

## Procedure

1. Scope the target: a named path scopes strictly to itself (never escalate a single grievance into a repo-wide sweep). On an explicit repo-wide request or blank invocation, rank VCS-tracked candidates by structural entropy (illegal states, state duplication, defensive fallback layers, indirection depth, branch density) and finish/commit one target before starting the next.
2. Separate in-scope cutover surfaces from external/persisted boundaries:
   - In-scope (interior plus exported/public surfaces whose callers all live in scope and migrate in the same VCS-recoverable change): cut over directly without asking.
   - External/persisted boundary (out-of-scope external consumers, reflective/dynamic channels static search cannot bound, wire or on-disk persisted data at rest, live external operator configs): present each surface and require an explicit per-surface `yes` (cut) or `no` (keep as contract); never cut on silence or blanket instructions.
3. State the consumer contract from call sites, consumer-seam tests, and required signatures—never from the old internals—then design the replacement from that contract alone:
   - Encode invariants in types and data layout first; derive dependent values instead of syncing mutable copies.
   - Parse untrusted input once at trust boundaries, trust types inside, and assert/panic immediately on broken interior invariants.
   - Collapse special cases into one general mechanism.
4. Walk the old implementation function by function and branch by branch, classifying every behavior with a one-line reason as `Essential` (fold into replacement) or `Residue` (delete, including defensive guards excluded by boundary parsing or types). Leave zero behavior unclassified.
5. Delete the old implementation, migrate every in-scope caller atomically, and leave zero compatibility shims, forwarding wrappers, or deprecation aliases. Delete or rewrite tests that pin demolished internals, cover every `Essential` behavior at the consumer seam with an independent oracle, verify zero surviving references to `Residue` symbols/imports/configs, pass the repository test suite, and commit atomically (or revert cleanly to the last green commit—never leave a half-demolished target).

Report restated contract, state-space and offensive-invariant gains, `Essential`/`Residue` classification, migrated callers, boundary decisions, green verifier output, and atomic commit SHA.
