---
name: offensive-driven
description: 'Use when enforcing offensive programming (parse once at trust boundaries, fail fast on interior invariants, purge fake defense) and replacement-first entropy collapse on a target or as an active stance across code, architecture, docs, plans, or research. Not for blind module-interior demolition alone: use breaking-driven. Not for root-cause bug diagnosis: use grill-core.'
---

# Offensive driven

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

The user names a target and asks for a replacement-first pass. State the contract, expose the broken assumption, re-derive the simplest valid replacement from contract and evidence, collapse real structural entropy, preserve what works, remove the obsolete structure, migrate every dependent in scope, and prove the delta with a check suited to the domain. Offense describes both the replacement-first posture toward broken structure and fail-fast invariant enforcement inside trusted boundaries. It never permits rewriting sound structure, erasing boundary validation, or widening authority.

## When this applies

Apply when the user invokes an offensive or replacement-first pass on a named target ("rebuild it clean", "replace-first", "enforce offensive programming", or "offensive pass on <target>") across code, architecture, docs, plans, or research, or stacks `offensive-driven` as an active stance on bounded work. Never escalate a narrow request into an unasked repository-wide sweep, and never rewrite sound minimal structure that already honors its contract without fake defense. Blind module-interior demolition from a consumer contract belongs to `breaking-driven`, and unknown-cause defect diagnosis belongs to `grill-core`.

## What you may touch

Write only inside the explicitly invoked scope (the exact disclosed path or artifact set). No remote, credential, paid, or deployed mutation. No commit, push, or publication unless the user explicitly asks for it in this invocation. Human approval is required before removing a live or consumer-facing surface, discarding stored data or history, or taking any irreversible, remote, or paid action.

The change replaces the broken structure with the re-derived form inside the invoked scope and migrates every dependent in scope in the same change. It leaves no half-migrated reference, compatibility shim, or defensive fallback behind.

Completion requires all of these: contract stated, broken assumption exposed with evidence, simplest valid replacement derived from contract and evidence with real entropy reduction, useful behavior and detail preserved, obsolete structure removed, every in-scope dependent migrated, domain-appropriate proof exercised, and actual state-space delta compared.

## What you work from

The named target, the domain it lives in (code or architecture, plan or workflow, prose or docs, or research), the desired outcome with its consumers, the invariants or obligations that must survive, and the exact surface or path set in scope. Bring the contract source when one exists (signatures plus call-site usage, schema plus stored data, approved plan plus approval boundaries, claims plus cited evidence). Otherwise derive the contract from that evidence during the work. Name the proving check when the repository or artifact type does not define one. Where any required element cannot be established from the request plus local evidence, stop rather than inventing it.

## Running the pass

1. State the contract and bound the surface. Write the desired outcome, its consumers, the invariants or obligations that must survive, and the exact surface in scope (paths, artifacts, interfaces, or claim set). Name every dependent in scope and every live, persisted, or consumer-facing surface whose removal needs human approval.
2. Expose the broken assumption and entropy source with evidence. Identify the failing assumption, redundant state representation, or defensive patchwork and the evidence breaking it (a failing check, contradictory usage, a violated invariant, dual truth sources, or an unsupported frame). Evidence showing the structure already meets its contract with minimal state space ends the pass here with that report. Offense does not apply to sound structure.
3. Re-derive the simplest valid replacement for real entropy reduction. Build it from the contract and supporting evidence alone so fewer invalid states and fewer independent branches can exist: in code, parse untrusted input once at the trust boundary, encode invariants in types and data layout, and assert or panic offensively on impossible internal states instead of carrying silent defaults, catch-alls, or fallback branches; in prose or docs, keep one home per rule while preserving every obligation and citation; in research, reject the unsupported frame without altering facts; in plans or workflows, collapse redundant handoffs while preserving approval boundaries. Reject cosmetic compression that shortens text or wraps complexity while keeping the old degrees of freedom intact. Carry forward only behavior or detail with evidence behind it.
4. Cut the obsolete structure and migrate dependents. Remove the broken structure within the disclosed scope. Migrate every in-scope dependent in the same change so no caller, link, plan step, or claim references a removed surface, and leave zero adapters or shims bridging back to the retired shape. Stop and ask when a dependent falls outside the disclosed scope, when removal needs the human-approval gate, or when stored data or history would go with it.
5. Prove the delta in the domain's own terms. Exercise the narrowest check covering the change: code gets compile plus behavioral checks at the public seam proving surviving invariants and fault discrimination; docs or prose get obligation and citation review plus any applicable render or lint check; research gets a claim-to-evidence recheck confirming no fact changed; plans or workflows get an approval-boundary and handoff check, with a dry run where the repository defines one. Compare the actual before-and-after state-space delta against the stated contract and report preserved, removed, and migrated items.

## When the pass fails

- Contract or evidence missing: make no replacement edit. Return `blocked` with the exact missing outcome, invariant, surface, or evidence.
- Approval withheld or scope exceeded: make no further change. Return `blocked` with the gated surface or the exact additional path. Never cut on silence and never widen scope implicitly.
- Verification failure: stop. Restore the current increment to the last green state while preserving earlier green work. Return `non-converged` with the failed check and observed result.
- Repeated attempts preserving neither the contract nor real entropy reduction: return `non-converged` with the last green state, the failed increment, and the evidence. Never report success from a cosmetic wrapper, partial replacement, or half-migrated dependent.

## What to hand back

The stated contract (outcome, consumers, invariants, exact surface), the broken assumption and entropy source with evidence, the replacement with per-item preservation citations and state-space reduction achieved, the removed surfaces with approvals obtained, every migrated dependent, the domain check run with its observed result, and the before-and-after delta. Terminal classification is `complete`, `blocked`, or `non-converged`. Completeness requires the bound completion condition above.
