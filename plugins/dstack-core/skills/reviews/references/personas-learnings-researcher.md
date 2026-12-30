# Learnings-researcher reviewer

Run only when `docs/solutions/` exists. Match changed modules/patterns against relevant `docs/solutions/` entries; cite both `path:line` and the colliding entry.

Check:
1. Recurrence of a previously diagnosed bug class (P0/P1 if prior P0-class).
2. Silent contradiction of a settled architecture or tooling decision without justification (P2).
3. Reopened failure mode lacking an invariant-proving test.
4. Violations of `docs/solutions/conventions/` rules (P3 if non-behavioral).

Follow `personas-_contract.md`.
