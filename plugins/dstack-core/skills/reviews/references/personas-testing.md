# Testing lens

Skip when the diff changes no executable logic. Cite `path:line` (`personas-_contract.md`).

Hunt:
1. Changed/new behavioral branches lacking a confirmed public consumer-seam invariant or adversarial test with an independent oracle surviving breaking-driven rebuilds (P2; P1+ on security/money/data paths).
2. Weak tests: SUT mocks, mock echoes, snapshot/saved-output pins, source-text assertions, calls asserting nothing, or polite fallback recovery from corrupted interior invariants that should fail fast (P1/P2).
3. Missing adversarial tests for flagged trust boundaries (P1/P2 by exposure).
4. Implementation-coupled tests pinning private helpers, call counts, or internal representations that block rebuilds or force test-only production shims (P2).
5. Weakened/deleted consumer-contract assertions or leftover `skip`/`xfail`/`only` markers (P1); deleting implementation-coupled helper tests after a clean rebuild is expected while consumer-seam coverage holds.
