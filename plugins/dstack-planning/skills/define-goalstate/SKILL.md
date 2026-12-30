---
name: define-goalstate
description: 'Use when the user wants the finished-system contract for a piece of work: behavior, protocols, allowed, forbidden, and impossible states with a state-space proof. Not for runtime verification.'
---

# Define goalstate

Author a formal finished-system contract partitioning state space into `allowed`, `forbidden`, and structurally `impossible` states with a concrete reachability proof and falsifiable success predicate. Persist only the single user-approved local contract file (delete/overwrite to roll back; zero remote writes or invented states).

## State partition and approval procedure

1. Elicit concrete system behaviors and governing protocols from the user.
2. Enumerate user-classified states without inventing unstated ones:
   - `Allowed` (`>=1`): concrete, observable configurations reachable from an initial allowed state via named protocol steps.
   - `Forbidden`: concrete contract-violating configurations, each paired with an unambiguous observable terminal failure behavior (`halt`, `rollback`, `bounded retry`, or `degrade-to-safe-mode`).
   - `Impossible`: configurations structurally excluded by types, design, or boundary invariants. Require the exact excluding invariant/boundary per state; reclassify as `forbidden` or `allowed` whenever "impossible" is merely unlikely or wished for.
3. Prove the partition: trace reachability sequences for every `allowed` state, trace the intervening boundary/failure handler on every sequence toward a `forbidden` state, and prove the named invariant blocks every allowed sequence from reaching each `impossible` state.
4. Define a checkable success predicate true on `>=1` allowed state and false on `>=1` forbidden state (rejecting drafts that cannot separate them). Present the full draft and write to the named local path only after explicit user approval (revising on rejection).
