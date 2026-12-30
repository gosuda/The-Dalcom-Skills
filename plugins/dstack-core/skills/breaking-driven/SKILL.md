---
name: breaking-driven
description: 'Use when bloated or high-entropy code needs breaking-driven re-derivation from its contract, demolishing old implementations and cutting over interior and in-scope exported APIs without shims or deprecation cycles, or when the user says "this module is bloated" or "break it and rebuild". Not for untracked data or changes without VCS rollback.'
---

# Breaking-driven development

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Some modules are past patching: layers of buildup, compatibility flags, defensive fallbacks, and indirection that multiply reachable states. This skill rebuilds such a module from its consumer contract instead of refactoring its old shape, targeting real entropy reduction: fewer live states, branches, concepts, and owners, never cosmetic line shortening or wrapper reshuffling. It works one target at a time, breaks and cuts over both interior and in-scope exported code surfaces directly, migrates all in-scope callers atomically, deletes everything the contract does not require, and verifies essential behaviors and fail-fast invariants.

It runs only where version control can undo it: every mutation touches VCS-tracked targets, and nothing is pushed remotely. Before the first deletion, the target paths must have no uncommitted changes; if they do, stop and report those paths, because reverting to the last green commit would discard them.

## Name the target

A named path goes straight to work. When the user stacks this skill with other directives as a standing stance and the current work has identifiable targets, apply it only to those targets without starting a repo-wide survey.

Outside that case, a blank invocation or explicit repo-wide wording is the only license to survey: rank candidates by real entropy signal (state multiplication, incompatible flags or modes, duplicate sources of truth, defensive fallback masks, indirection depth, and branch density rather than raw line count alone), then work the list in order, one target committed before the next begins. Never escalate a named target into a whole-tree campaign.

## Separate in-scope cutovers from gated boundaries

Inventory the target's consumers and classify every surface into one of two classes:

*   In-scope cutover: internal code and exported or public code APIs whose callers live inside the authorized scope and can be migrated in the same VCS-recoverable change. Demolish and cut these over directly without compatibility shims, expand-contract phases, or deprecation cycles, and without pausing for extra confirmation.
*   Gated external or persisted boundary: on-disk or wire data formats at rest where breaking would discard or strand stored data, unresolved external or dynamic consumers outside the authorized scope that cannot be migrated in this change, operator credentials, spending, or irreversible effects.

Every consumer channel that static analysis cannot resolve inside scope (external integrations, unmigrated downstream repositories, persisted schemas at rest, dynamic string dispatch reaching outside the tree) stays in the gated boundary class until evidence resolves all callers in scope or an explicit yes authorizes the cut. Switch to non-breaking preservation on in-scope exported APIs only when the user explicitly asks not to break the API.

## Write the contract, then look away

State what the target owes its callers, sourced from call-site usage, existing behavioral tests, and required domain invariants (never from the target's old internals), and build the replacement from that contract alone. Enforce offensive programming in the new design: parse untrusted inputs once at the trust boundary, represent valid states directly in types, and fail fast with assertions or panics on broken internal invariants instead of carrying forward defensive null guards or silent fallbacks.

## Walk every old behavior

Go through the old implementation function by function and branch by branch, and classify each behavior before cutting. Read for observable obligations rather than old structure: branches, boundary validations, side effects, ordering guarantees, error semantics, and state transitions. Classify each behavior with a one-line reason as one of:

*   Essential: fold it into the general case of the replacement so special cases collapse rather than branch.
*   Residue: cut it (dead flags, compatibility shims, deprecation aliases, defensive checks for type-excluded states, swallowed-error fallbacks, and obsolete branches).

Performance tuning beyond structural simplification is out of scope; benchmark separately when the target is hot. Nothing is cut or kept without its classification.

## Gate only persisted data and unmigrated external boundaries

In-scope cutover surfaces need no ask: demolish the old shape and migrate every in-scope caller to the cleaner contract in the same change. For any gated external or persisted boundary surface, present the surface, its unmigrated external consumer or stored-data consequence, and recovery limits, and record an explicit human answer before touching it:

*   Yes: cut or migrate it as approved.
*   No: keep that external or persisted contract intact and isolate it cleanly at the edge.

Cut no gated surface on silence or after a no. A blanket phrase such as `do all of it` never authorizes discarding stored data or breaking an unmigrated external consumer; each gated boundary needs its own yes or no.

## Demolish, migrate, test, commit

Delete the old implementation, every surface reachable only from it, and every compatibility adapter, alias, or deprecation wrapper. Writing an adapter from the new shape back to the old resurrects the demolished entropy under a new name and is forbidden. Migrate all in-scope callers, run the repository's verification suite, and cover every essential behavior and boundary or fail-fast invariant with invariant or adversarial tests. Commit each target atomically before starting the next. A search for every symbol classified residue must return nothing (no unused imports, deps, types, flags, or files survive). Half-demolished is the forbidden state: finish a target with all in-scope callers migrated or revert it via version control to the last green commit.

## When it goes wrong

- Residue remains: symbols, imports, shims, config keys, or doc references classified residue still resolve. Delete them; do not finish until the search is empty.
- Verifier red: the repository's tests or build fail against the replacement or migrated callers. Fix the replacement and caller migration or revert the target; never ship red or swallow the failure.
- Campaign stalled mid-target: a target is half old, half new. Finish it inside scope or revert it to the last green commit; never ship the middle.
- Divergence unclassified: old behavior was neither folded in as essential nor cut as residue. Complete the walk before proceeding.
- Gated boundary cut without an answer: stored data or an unmigrated out-of-scope consumer contract was broken on silence or after a no. Restore it from version control and settle the gate.
- Scope exceeded: a repo-wide sweep ran off a named target. Revert the untargeted work.
- Never report the work as done while any of these conditions holds.

## What you hand back

Each target produces a clean breaking cutover: consumer contract restated, replacement derived with offensive fail-fast invariants and reduced real state-and-branch entropy, every old behavior classified essential or residue, all in-scope callers and exported surfaces migrated with zero shims or deprecation cycles, residue deleted, essential behaviors verified, and target committed atomically with the verifier green.
