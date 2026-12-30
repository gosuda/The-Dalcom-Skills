---
name: schedule-dependency-waves
description: 'Use when work units carrying declared dependencies must be ordered into execution waves before any dispatch, including detecting a dependency cycle. Not for partitioning one issue into disjoint write sets: use diamond-task. Not for concerns with no dependencies: use fan-out.'
---

# Schedule dependency waves

Compile caller-supplied work units and declared dependency edges into topological execution waves at one named local schedule artifact path (read-only on the work tree; delete artifact to roll back; zero inferred edges, unit splits/merges, dispatch, or remote writes).

## Strict validation and wave assignment

1. Validate inputs at the boundary before touching the artifact path (leaving any existing file byte-unchanged on failure): reject empty unit sets (emitting no empty file), duplicate or unreadable unit names, and any edge endpoint missing from the supplied unit set (deduplicating identical `A->B` edges).
2. Run cycle detection; on any cycle, reject dispatch, name participating units, and write nothing.
3. Assign each unit to `1 + max(dependency waves)` (wave 1 for zero-dependency units) so every dependency sits in a strictly earlier wave.
4. Write the schedule artifact listing topological waves, units, and justifying edges per unit, and report wave 1 as ready now (or return the exact rejection report with zero writes).
