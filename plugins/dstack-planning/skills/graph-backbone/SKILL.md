---
name: graph-backbone
description: 'Use when defining, revising, or gate-replanning the project structural backbone in project-root graph.yaml. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Graph backbone

Maintain the project-root `graph.yaml` (`odin.graph/v1`) as its sole writer across three operations (`create`, `topology change`, `focus replan`). Local single-file write only (`minimap` is its only reader; zero node execution, VCS, or remote writes; byte-checkpoint before mutation and restore/delete on failure).

## Schema validation, approval gate, and deterministic replay

1. Resolve project root, bind writes strictly to `<root>/graph.yaml`, byte-checkpoint any existing file, and read `references/graph-schema.md`.
2. Classify operation and require exact inputs (`invalid-input` on omission): `create` or `topology change` (any node/edge add, remove, ID/endpoint, or type edit) requires full nodes/edges, unique non-empty `revision`, and unambiguous append-only transition-ledger format on `topology change` (`ledger-undefined` if absent/ambiguous); `focus replan` requires existing `graph.yaml`, named gate, and permitted focus-node IDs (`gate-violation` if missing/out-of-gate).
3. Parse and enforce closed schema (`schema-rejected` on violation): `schema: odin.graph/v1`, non-empty `revision`, unique non-empty node IDs + labels, node types in `{Invariant, Surface, Store, Hazard, Decision}`, edge types in `{constrains, reads, writes, fails-when}` with existing endpoints, and verbatim preservation of all unknown top-level/record fields.
4. For `create` or `topology change`, display the frozen revision/nodes/edges and require explicit human approval (`approval-withheld` if declined; append transition without rewriting prior ledger entries). For `focus replan`, keep `revision`, `nodes`, `edges`, and ledger byte-identical and mutate only the named gate's focus-node data.
5. Serialize twice from checkpoint and require byte-identical replay (`nondeterministic-replay` restores checkpoint), write `graph.yaml`, read back and re-verify every invariant (`write-verification-failed` restores checkpoint or deletes newly created file; return `blocked` if restore fails), then return `created`, `revision-appended`, or `focus-replanned` with revision, write set, replay digest, and checkpoint identity.
