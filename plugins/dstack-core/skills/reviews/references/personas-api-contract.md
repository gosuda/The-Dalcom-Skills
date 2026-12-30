# API contract lens

Run only when the diff changes exported, wire, or persisted contracts. Use `ast-grep` for signatures and whole-repo search for callers. Cite `path:line`; follow `personas-_contract.md`.

DStack enforces direct breaking cutovers for in-scope callers: changing an internal or in-scope exported API and migrating all in-scope callers in the same diff with zero shims is valid and NOT a finding.

Hunt:
1. Changed exported signature, return/error type, or behavior with an unmigrated in-scope caller left behind (P1).
2. Missing boundary validation letting invalid external data cross into trusted types (P1).
3. Compatibility shims, deprecated aliases, or dual paths kept when all callers are in scope and should be migrated directly (P2).
4. Unapproved break to an out-of-scope external consumer, wire protocol, or on-disk persisted format (P0/P1).
5. Silent semantic change under an unchanged signature that breaks caller invariants (P0/P1).
