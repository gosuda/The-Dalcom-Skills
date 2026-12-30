---
name: offensive-driven
description: 'Use when replacing a broken assumption or high-entropy structure from its contract across code, architecture, docs, plans, or research, or enforcing offensive fail-fast invariants instead of defensive internal guards and incremental patches. Not for narrow root-cause bug fixes without structural rot: use grill-core.'
---

# Offensive driven

Replace broken assumptions and high-entropy structures from their contract rather than layering patches or defensive internal guards. Parse untrusted input once at trust boundaries, encode invariants in types and data layout, fail fast (`assert` or `panic`) on impossible internal states, cut over interior and in-scope exported surfaces atomically with all in-scope dependents migrated, and prove the state-space reduction. Local VCS-recoverable writes only inside scope; ask before breaking out-of-scope consumers you cannot migrate, discarding stored data or history, or taking remote, credential, paid, or irreversible actions.

## Procedure

1. Bound the contract and scope: state the target outcome, consumers, surviving invariants, exact paths/artifacts in scope, all in-scope dependents, and any out-of-scope consumer or persisted data surface requiring human approval. Stop as `blocked` if required contract evidence is missing.
2. Expose the broken assumption and entropy source with evidence (failing check, violated invariant, synchronized mutable copies, dual truth sources, or defensive fallback layers). If evidence shows the current structure already meets its contract with minimal state space, stop and report that no replacement is needed.
3. Re-derive the replacement from contract and evidence alone to collapse real entropy:
   - Code/architecture: parse untrusted input once at the trust boundary, make illegal states unrepresentable, and assert/panic offensively on broken interior invariants with zero silent defaults, catch-alls, or post-boundary null checks.
   - Docs/prose: keep one authoritative home per rule while preserving every obligation and citation.
   - Research: discard unsupported frames without altering verified facts.
   - Plans/workflows: collapse redundant handoffs and ceremony while preserving genuine approval gates.
4. Cut the old structure and migrate every in-scope dependent atomically in the same change. Leave zero compatibility shims, adapters, aliases, or dual paths. Pause for approval only if a cut reaches an out-of-scope consumer, stored data/history, or irreversible external state (`blocked` if withheld).
5. Run the domain verifier (compile + public-seam behavioral invariant checks for code; obligation/citation/lint checks for docs; claim-to-evidence audit for research; boundary/handoff dry run for plans). Revert the increment to the last green state and return `non-converged` if verification fails or real state-space entropy does not drop.

Report contract, exposed broken assumption, state-space/invariant delta, migrated dependents, removed surfaces, verification output, and terminal status (`complete | blocked | non-converged`).
