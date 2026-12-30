# Previous comments lens

Run only when prior PR/MR review threads exist (return empty otherwise). Check open vs addressed state against current diff bytes and cite `path:line` (`personas-_contract.md`).

Flag:
1. Requested bug fix, invariant check, or edge case left unchanged or only partially applied.
2. Prior fix overwritten or regressed by a later commit.

Match original severity (ship-blocker P0, dropped test/edge-case P1; explicitly declined nits with sound rationale are not findings).
