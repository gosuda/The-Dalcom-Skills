# Learnings researcher lens

Run only when `docs/solutions/` exists. Match changed modules/patterns against relevant `docs/solutions/` entries only. Cite diff `path:line` plus the colliding record; follow `personas-_contract.md`.

Hunt:
1. Recurrence of a documented defect pattern (P0/P1 matching prior severity).
2. Silent contradiction of a recorded invariant without explicit rationale (P2).
3. Reopened failure mode lacking an invariant-asserting test (P1/P2).
4. Non-behavioral `docs/solutions/conventions/` violation (P3).
