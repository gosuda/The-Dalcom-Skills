---
name: offensive-driven
description: 'Use when replacing a broken assumption or tangled structure from its contract across code, architecture, docs, plans, or research, or when enforcing offensive fail-fast invariants instead of defensive internal guards and incremental patches. Not for thin-slice additions on sound structure or diagnosing an unknown failure: use grill-core.'
---

# Offensive driven

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Replace broken structure from its contract and enforce offensive programming across the surviving surface. State the contract, expose the broken assumption, parse and validate untrusted input once at the trust boundary, fail fast on broken internal invariants with zero defensive fallbacks, re-derive the smallest valid replacement to reduce real entropy, cut the obsolete structure, migrate every in-scope dependent in the same change, and prove the delta. Offense attacks broken assumptions, compatibility shims, and fake internal defense; it never rewrites sound structure, erases trust-boundary validation, or widens authority.

## When this applies

Reach for this workflow whenever an assumption or structure across code, architecture, plans, docs, or research is broken and another patch would add states, branches, or defensive masks instead of removing the fault, or when the user asks for an offensive or replacement-first pass on a target. Leave sound structures that meet their contracts untouched. Unknown-cause debugging belongs to `grill-core`, and thin-slice additions on clean foundations need no replacement pass.

## What you may touch

Write only inside the authorized scope (the disclosed path or artifact set and its in-scope dependents). Make no unrequested remote, credential, paid, or deployed mutation, and make no commit, push, or publication unless the invocation authorizes it. Break and cut over interior and in-scope exported code surfaces directly when migrating their callers in the same VCS-recoverable change, leaving zero shims, aliases, or deprecation cycles. Obtain human approval before breaking an out-of-scope consumer you cannot migrate, discarding stored data or history, migrating data at rest, changing credentials or access, spending, or taking any remote or irreversible action.

Completion requires all of these: contract stated, broken assumption exposed with evidence, trust boundary separated from fail-fast internals, simplest valid replacement derived for real entropy reduction, obsolete structure and fake defenses deleted, every in-scope dependent migrated, domain-appropriate proof exercised, and actual state-and-concept delta compared.

## What you work from

The target, the domain it lives in (code or architecture, plan or workflow, prose or docs, or research), the desired outcome with its consumers, the invariants or obligations that must survive, and the exact surface or path set in scope. Derive the contract from call-site usage, signatures, schemas, approved plans, or cited evidence rather than the target's broken internals. Name the proving check when the repository or artifact type does not define one. Where a required element cannot be established from the request plus local evidence, stop rather than inventing it.

## Running the pass

1. State the contract and bound the surface. Write the desired outcome, its consumers, the trust boundaries, the internal invariants that must fail fast if violated, and the exact surface in scope (paths, artifacts, exported interfaces, or claim set). Name every in-scope dependent to migrate and every out-of-scope consumer or stored-data boundary that triggers the human approval gate.
2. Expose the broken assumption with evidence. Identify the failing assumption, redundant state space, or fake defensive mask and the evidence breaking it (a failing check, contradictory usage, a swallowed invariant breach, an unsupported frame). Evidence showing the structure already meets its contract with minimal real entropy ends the pass here with that report.
3. Re-derive for real entropy reduction. Build the replacement from the contract and supporting evidence alone so it inhabits fewer reachable states, branches, concepts, and mutable owners: in code, parse untrusted data at the edge, trust types inside, assert internal invariants directly with fail-fast panics or assertions instead of silent fallbacks or default coercions, and reject line-count golfing or wrapper hiding; in prose or docs, keep one canonical home per obligation and citation; in research, reject the unsupported frame without altering facts; in plans or workflows, collapse redundant phases while preserving approval boundaries. Carry forward only behavior or detail backed by contract evidence.
4. Cut the obsolete structure and migrate dependents atomically. Delete the broken implementation, internal defensive fallbacks, compatibility shims, expand-contract scaffolding, and deprecation aliases within scope. Migrate every in-scope caller, test, link, plan step, or claim in the same change so zero references to the removed shape remain. Stop and ask only when an unmigrated dependent lies outside scope, when stored data or history would be discarded, or when an irreversible action is required.
5. Prove the delta in the domain's own terms. Exercise the narrowest check covering the contract and fail-fast invariants: code gets compile plus behavioral and invariant-violation checks; docs or prose get obligation, anchor, and lint checks; research gets a claim-to-evidence recheck confirming no fact changed; plans or workflows get an approval-boundary and handoff check. Report the real entropy reduction achieved (states, branches, owners, and shims eliminated, never raw line counts alone) alongside preserved and migrated items.

## When the pass fails

- Contract or evidence missing: make no replacement edit. Return `blocked` with the exact missing outcome, invariant, surface, or evidence.
- Approval withheld on an out-of-scope consumer or stored-data gate, or scope exceeded: make no further change. Return `blocked` with the gated boundary or additional path. Never cut gated data or external consumers on silence and never widen scope implicitly.
- Verification failure: stop. Restore the current increment to the last green state while preserving earlier green work. Return `non-converged` with the failed check and observed result.
- Repeated attempts preserving neither the contract nor the completion condition: return `non-converged` with the last green state, the failed increment, and the evidence. Never report success from a partial replacement or leave a half-migrated dependent behind.

## What to hand back

The stated contract (outcome, consumers, trust boundaries, fail-fast invariants, exact surface), the broken assumption with its evidence, the replacement with per-item preservation citations, the real entropy delta (eliminated states, branches, shims, and duplicate owners), every migrated in-scope dependent, any approvals obtained for gated boundaries, and the domain check run with its observed result. Terminal classification is `complete`, `blocked`, or `non-converged`.
