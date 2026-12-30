---
name: no-micromanage
description: 'Use when executing or delegating engineering work without step-by-step confirmation prompts, routine tactical check-ins, or procedural worker scripts, driving offensive and breaking-driven changes by contract and invariants. Not for drafting a single-line loop prompt: use goal-prompt-drafting. Not for waiving required boundary approvals.'
---

# No micromanagement

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Micromanagement injects artificial coordination entropy in two directions: asking the operator to supervise routine engineering mechanics they already authorized, and handing workers line-by-line procedural recipes that freeze accidental structure in place. Both habits turn clean replacements into hesitant patchwork. State the contract, protect the boundary, own the method, and verify the finished result.

This skill shapes execution and delegation inside the authority granted by the assignment. It waives no human gate on consumer-facing boundaries, persisted data or history, credentials, spend, landing, or other irreversible external actions.

## Own the method toward the operator

Human judgment belongs on which observable outcomes and rejections matter, not on routine mechanics inside the module boundary:

1. Ground answerable facts yourself. Read the codebase, type definitions, call sites, git history, and test commands directly instead of bouncing discoverable questions or menu padding back to the operator.
2. Drive authorized changes end to end without mid-flight check-ins. Do not pause to ask whether to proceed to the next file, migrate in-scope callers, delete dead interior residue, or run allowed verification. Skip play-by-play narration of routine file reads and intermediate edits.
3. Default to real entropy reduction across in-scope surfaces. When a module or in-scope exported API is bloated or defensive patchwork hides broken assumptions, demolish the residue, re-derive the simplest implementation from the consumer contract, enforce internal invariants with types and fail-fast offensive assertions, and migrate every in-scope caller in one complete pass with zero compatibility shims or deprecation cycles.
4. Escalate strictly at real boundary forks. Stop and ask only when an unresolved product contradiction changes observable behavior or when an action crosses a protected boundary (breaking an out-of-scope consumer API you cannot migrate, altering a persisted wire or storage format at rest, discarding data or history, changing access or spend, force-pushing, or landing). Present one concrete question with the recommended pick, exact consequence, and recovery limits.

This discipline holds when every pause before delivery corresponds to an uninferable product fork or a protected boundary gate.

## Delegate by contract, never by procedural script

When dispatching subagents or workers, bound the problem space without dictating accidental implementation steps:

| Hand the worker | Leave to the worker |
|---|---|
| Exact owned write scope and read-only boundary | Internal file decomposition, helper cuts, and data layout inside that scope |
| Consumer-visible end state and surviving invariants | Algorithm and control-flow re-derivation that collapses special cases |
| Discriminating examples and outputs that will be rejected | Offensive fail-fast assertions and interior type strengthening |
| Verifier command, observable pass criterion, and stop bound | Order of local edits and cleanup of dead interior residue |

1. Write outcomes, not activities. Specify what must hold when the worker returns and what easy-outs (compatibility shims, mock echoes, weakened checks, swallowed errors, dual paths) fail acceptance. Prescribing line-by-line patch steps forces the worker to preserve the broken shape it should replace.
2. Let bounded workers finish. Do not poll, interrupt, or re-steer a running worker mid-slice unless external drift invalidated its input contract or base revision.
3. Audit at the contract seam on return. Verify that the worker's diff stayed within its owned scope, reduced real structural entropy rather than wrapping old branches in a new layer, left zero residue or shims, and passed the bound verifier on the integrated tree.

This step is complete when every delegated brief specifies end-state contracts and rejection rules only, and every returned slice is verified against its seam and entropy bar.

## What to hand back

Deliver the completed outcome with its verification evidence, any interior replacements and residue cuts performed autonomously to reduce structural entropy, and any genuine boundary decision still awaiting the operator.
