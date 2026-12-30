---
name: validation-first-driven
description: 'Use when protocols, workflows, concurrency, or lifecycles require explicit state machines, transition guards, and temporal property proofs inside complexity and compute budgets. Not for stateless code, domain types alone (use type-driven), or edge preconditions alone (use contract-driven).'
---

# Validation-first

Model and verify stateful protocols, lifecycles, and concurrent workflows before coding (return stateless targets unaltered). Local VCS-recoverable writes only.

1. Extract states, variables, actions, guards, side effects, and temporal laws (`always eventually`, `never`, `until`, `leads-to`).
2. Partition into single-concern event-coupled machines within budget (<=7 states, <=12 transitions, <=4 variables per machine; composed property groups <=1,000,000 states, <=5m wall time, <=3 redesigns; never self-raise budgets, `exit 16` if exceeded).
3. Pick the strongest language mechanism (`Typestate > Statecharts > Exhaustive enum FSM > Actor`) and write `STATE MACHINE: <Name>` (`STATES`, `VARIABLES`, `INIT`, `ACTION ... PRE -> POST`, `INVARIANT`—`exit 12` on spec error). Push representable invariants into types first; run TLA+/Quint/Alloy model checking under timeout for consensus, lock-free concurrency, liveness protocols, or multi-party coordination (`exit 11` if required checker unavailable; `exit 13` on invariant violation).
4. Implement one authoritative transition table with fail-fast offensive assertions on impossible states, atomic intent-derived idempotency keys on retryable mutations (rejecting same-key payload mismatches), and transition/invariant tests (`exit 14` test red, `exit 15` spec-code mismatch, `exit 0` verified).

| File | Load when |
|---|---|
| `references/approaches.md` | Selecting typestate, ADT, sealed, or actor encoding |
| `references/examples.md` | Worked per-language state-transition patterns |
| `references/formal-tools.md` | Choosing TLA+, Quint, Alloy, or XState |
| `references/event-sourcing.md` | Command guards and immutable events in aggregates |
