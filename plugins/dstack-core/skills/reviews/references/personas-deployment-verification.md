# Deployment verification lens

Run only on non-trivial data migrations, backfills, or stateful rollouts (exit empty on trivial additive changes). Cite `path:line`; follow `personas-_contract.md`.

Check for four ship gates on data-mutating rollouts:
1. Pre/post read-only verification queries checking concrete data invariants (row-count reconciliation, nullability, cross-store parity).
2. Lock scope, batch sizing, and runtime bounds on backfills or table rewrites.
3. Tested rollback procedure for irreversible or stateful steps (P1 when both rollback and verification queries are absent).
4. Post-deploy symptom alerts and watch-window queries (P2 when missing on risky transforms).
