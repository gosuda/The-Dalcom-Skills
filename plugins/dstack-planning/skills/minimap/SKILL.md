---
name: minimap
description: 'Use when the user needs a compact read-only current-work view from Git state, recorded test evidence, and optional graph.yaml. Not for tasks that need source or remote-system changes.'
---

# Minimap

Render one read-only snapshot joining live Git state, the latest recorded test artifact, and optional project-root `graph.yaml` into three claim buckets: `conquered`, `disputed`, and `fog`. Never run tests or mutate files, VCS, credentials, or remotes.

## Snapshot validation and three-way claim join

1. Resolve one unambiguous repo/worktree root and read Git commit SHA, tree OID, dirty paths, conflicts, and branch/upstream state (return `blocked: git-unavailable` or `blocked: evidence-read-failure` if unreadable or mutated mid-read).
2. Locate the unique latest recorded test artifact by explicit completion time or repo-defined order (absent/unordered yields `fog`; present artifacts lacking named checks, outcomes, and commit/tree binding halt `blocked: invalid-recorded-test-result`). Matching commit/tree binding is current; non-matching binding is stale contradiction evidence.
3. If `<root>/graph.yaml` exists, read `references/graph-schema.md` first and validate `schema: odin.graph/v1`, non-empty `revision`, unique node IDs + labels, nodes in `{Invariant, Surface, Store, Hazard, Decision}`, and edges in `{constrains, reads, writes, fails-when}` with valid endpoints (ignoring unknown fields; halting `blocked: invalid-graph` on schema violation; absent `graph.yaml` adds an explicit `fog` graph-knowledge claim).
4. Build the minimal grounded claim set retaining source identities and classify each claim under exactly one heading (keeping all three headings `conquered`, `disputed`, `fog` even when empty):
   - `disputed`: sources contradict, test binding is stale, or dirty paths touch the claim.
   - `fog`: applicable evidence is missing (absent graph or absent/unordered test result).
   - `conquered`: all applicable evidence is current and agrees.
