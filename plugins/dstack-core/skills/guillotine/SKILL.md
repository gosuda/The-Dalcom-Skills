---
name: guillotine
description: 'Use when dead, duplicate, superseded, or generated residue must leave more than one artifact class of a repo or subsystem, preserving behavior. Not for a single enumerated record set with no cross-artifact consumers.'
---

# Guillotine

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Some code is wrong. This skill cuts cross-artifact entropy: dead paths nobody calls, duplicate owners of the same fact, compatibility shims and superseded implementations the canonical path already covers, defensive fallback residue for impossible states, or generated copies checked in beside their generator. When that entropy spreads across more than one kind of artifact (code plus docs plus tests plus config plus workflows), cut it here so only one canonical owner and live path survive. Never chase raw file or line counts by hiding branches or deleting load-bearing proofs. If the mess is a single enumerated record set with no cross-artifact consumers, this is the wrong tool.

Everything you do stays inside version-tracked files, and version control is your rollback. You never touch remote state, rewrite history, migrate stored data, handle credentials, or delete anything untracked or critical. In-scope code and cross-artifact cuts whose in-tree consumers migrate cleanly to one surviving owner need no second approval; cuts that discard stored data or history, break unmigrated out-of-scope consumers, touch untracked files, or change external user commands outside the requested scope require explicit authority first.

## Name what must not change

Before anything else, name the subsystem or repository region being cut and write down its observable boundary: the commands, public routes, generated outputs, or user scenarios that must behave identically after the cut. Also pin down the repository-native gate command that defines "passes" (required, or discoverable in the repo).

If no boundary can be named, stop before editing. An unprovable boundary means an unprovable cut.

## Build the ledger, then classify it

Walk every artifact class the residue touches (code paths, documents, tests, dependencies, configuration entries, workflows, generated files) and give each candidate one ledger entry: the job it claims, its live callers or readers, its source of truth, and which kind of residue you suspect it is.

Then classify every candidate into exactly one of these five:

| Category | Meaning |
|---|---|
| Dead | No live caller, route, import, loader, build step, or documented consumer. |
| Duplicate | Another artifact owns the same fact or operation, and all consumers can move to it. |
| Superseded | The active path covers the required contract and no supported path selects the old one. |
| Generated residue | The repository generator reproduces the required output and does not select this copy. |
| Keep | The evidence still names a live job, even if the artifact is ugly. Ugly is not dead. |

Every candidate you examine gets exactly one label, and a candidate you did not examine is marked unread instead.

Fix the boundary, classification rubric and candidate corpus revision before auditing. Record every candidate's disposition, including keep, and mark any candidate not examined as unread. For the reviewed subset report confirmed / (confirmed + overturned) with its denominator, never a bare verified number, and do not extrapolate to unread candidates.

## Prove the cut from both directions

For each candidate, search outward from the candidate to its consumers, then inward from each required consumer back to its owner. Where static references cannot settle necessity, run a focused behavioral, mutation, build, or generation probe and let it decide.

A cut proceeds only on bidirectional proof: both search directions agree with the classification, or a probe settled the ambiguous case.

## Stop and ask when the cut reaches a live surface

If the proposed cut breaks an out-of-scope consumer you cannot migrate, removes an unrequested user-facing command, or touches stored data at rest, history, remote state, an untracked file, a credential, or another irreversible target, stop. Show the exact consequence and offer a recoverable alternative, then wait for explicit authority. Name the target, the evidence, and the recovery path. Nothing proceeds on implication.

## Cut one closed slice at a time

Work in dependency-closed slices: move every live consumer to the single surviving owner first, then delete the obsolete implementation, the tests that protected only obsolete behavior, dependency entries, configuration, workflow steps, and generated copies together. Leave no aliases, shims, dual paths, tombstones, or "deprecated" wrappers behind, so that every required consumer resolves to one live owner.

Then regenerate every repository-owned surface the cut touched. If the generator recreates the removed residue, the generator's source selection is the bug; fix it there instead of hand-deleting its output again.

A cut can remove the only consumer of another artifact. For example, removing an obsolete job can leave its script, fixture, and configuration entry without a reader. Trace each newly unused input back to its owner and check for other consumers in every affected artifact class. Add the exposed candidates to the same ledger and apply the original proof, scope, and approval rules. Repeat after each verified slice until no new cut qualifies. Report out-of-scope owners instead of extending the boundary.

## Prove the boundary held

Exercise every named boundary element and run the repository-native gate. Then re-run the route, import, registration, and source-of-truth searches: the old path must be absent everywhere, and every required consumer must resolve to one live owner. Search the committed tree at the new revision rather than the working copy, and distinguish a move (old path removed, new path added) from a deletion before claiming absence. Verify the post-cut tree against the tested tree; for a merge or integration, verify both sides on that tested tree.

When something fails, restore the smallest failed slice from version control, correct its ledger classification, and continue with the remaining proven cuts. A classification error is reported, not hidden.

## When the evidence turns against a candidate

- A candidate still has a live consumer: reclassify it as keep, or widen the slice so that consumer moves inside it.
- Two artifacts both look canonical: stop cutting and establish one owner before deleting either copy.
- A test fails only because it asserts obsolete internals: prove the observable contract elsewhere first, then delete or rewrite the test. Never weaken a real boundary test to make the cut pass.
- A dependency looks unused but participates in loading, build, or delivery: keep it until a real package or artifact probe proves removal safe.

## What you hand back

The candidate ledger with a cut-or-keep verdict per entry, the removed paths grouped by artifact class, the surviving owner of each moved consumer, the observable-boundary evidence, the native gate results, and any approval-gated remainder left for explicit authority.
