---
name: state-machine-workflow
description: 'Use when work has distinct modes and the user wants states, events, guards, outcomes, illegal transitions, not a prose todo list. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# State machine workflow

Specify event-driven modal domain behavior as a complete, type-encodable state machine (states, guarded transitions, observable outcomes, and forbidden transitions) written to one human-approved project file (delete file to roll back; zero remote writes).

## Eight-step machine derivation

1. Require a concrete domain, owning entity, and boundary (stop and ask if vague), and confirm scope with the user first.
2. Enumerate every mode as a noun/adjective-noun state with an entry condition and `>=1` outgoing transition (unless terminal).
3. Define every valid transition with `(source, destination, event, observable guard, concrete outcome/side effect)`, surfacing contradictory guards or unreachable states before writing.
4. Bind concrete observable artifacts/signals/return values to all milestone and terminal states.
5. Explicitly list forbidden state-to-state shortcuts with invariant rationale so illegal states/moves become unrepresentable.
6. Verify four structural invariants: zero dead non-terminal states, every path from initial state can reach a terminal/outcome state, deterministic `(state, event, guard)` determinism, and in-scope observable guards.
7. Present the full table/diagram for explicit user approval (revising on rejection; marking open sections explicitly rather than emitting stubs if partial), then write in the project's preferred format (Markdown table, Mermaid, or code).
