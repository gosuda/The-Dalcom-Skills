# Testing lens

Skip when the diff changes no executable logic. Cite `path:line` (`personas-_contract.md`).

Hunt:
1. Changed/new behavioral branches lacking a consumer-seam invariant or adversarial test with an independent, refactor-surviving oracle (P2; P1+ on security/money/data paths).
2. Weak tests: SUT mocks, mock echoes, snapshot/saved-output pins, source-text assertions, or calls asserting nothing (P1/P2).
3. Implementation-coupled tests pinning private helpers that block breaking-driven internal refactors (P2).
4. Weakened/deleted assertions or leftover `skip`/`xfail`/`only` markers (P1).
