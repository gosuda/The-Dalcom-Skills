---
name: learn-foundational
description: 'Use when the operator asks to learn foundational engineering principles, domain know-how, or real entropy-reduction mechanics from an active session, diff, or pull request from first principles, or invokes learn-foundational, learn-me, or learn-human-from-session. Not for a plain status summary: use recap-chat-changes. Not for writing a repository invariant record: use compound.'
---

# Learning first principles from a session or pull request

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Agent speed creates operator comprehension debt when code lands faster than the human extracts the principles behind it. Chronological change summaries ("we edited file A, then updated test B") add prose without reducing the operator's uncertainty about how the system actually works. This skill mines an active session, local diff, or pull request and teaches the irreducible first principles, causal mechanics, offensive invariants, and real entropy reductions inside that work so the operator gains durable engineering capability.

This workflow is strictly read-only. Mutate no files, git refs, issues, pull requests, credentials, or remote state; deliver the teaching synthesis in chat only.

## 1. Ground the evidence surface

Identify the concrete work under study before abstracting anything:

- Use the named pull request, commit range, or diff when supplied, reading its real changed files, surrounding callers, and review discussion through available read-only local or forge tools.
- When no target is named, study the substantive engineering work performed in the current session and working tree.
- If neither session engineering work nor readable diff or pull request material exists, state what input is needed and stop rather than inventing a generic textbook lecture.

Strip mechanical churn first (generated manifests, lockfile bumps, pure formatting). Focus on the one to three load-bearing decisions where representation, invariants, failure handling, or module boundaries moved. If the target contains only mechanical churn with no substantive principle underneath, state that finding plainly in two sentences and stop.

This step is done when every claim to be taught is anchored to specific files, symbols, diffs, or verified session observations, with unverified external context labeled ungrounded.

## 2. Reduce the work to irreducible primitives

Discard chronological session storytelling and framework-specific ceremony. Decompose each load-bearing decision down to the primitives the problem cannot exist without:

1. Name the governing domain, runtime, hardware, protocol, or mathematical constraints (such as memory ownership and cache locality, state-machine totality, happens-before causality, idempotency under retry, parse-boundary totality, or blast-radius isolation).
2. Introduce every prerequisite concept in prerequisite order in one plain sentence before using it to explain a dependent mechanism. When two concepts genuinely form a mutual cycle, name the cycle explicitly and state each member's role in it.

This step is done when every technical mechanism in the lesson traces directly to stated primitives and constraints rather than "best practice" slogans or historical habit.

## 3. Audit real entropy reduction, offensive invariants, and breaking cuts

Analyze how the session or pull request changed the system's state space and structural entropy, teaching both what succeeded and where hidden entropy still lives:

| Lens | Question to answer from the diff or session |
|---|---|
| Real versus fake entropy reduction | Did the change shrink representable invalid states, branching paths, state lifetimes, and duplicate truth sources, or merely compress syntax and hide complexity behind a wrapper or compatibility shim? |
| Offensive invariant placement | Where are untrusted inputs parsed at the boundary, and where do types, data layout, and fail-fast assertions make broken interior states unrepresentable or immediately fatal instead of masked by silent defaults and catch-alls? |
| Breaking-driven re-derivation | Did the work re-derive a clean implementation from the consumer contract and delete obsolete residue, or layer a defensive patch onto accumulated branches that a clean demolition would eliminate? |

Anchor every observation to exact before-and-after code shapes in the target. When the inspected change left defensive residue or patch buildup behind, show the concrete first-principles cut that would collapse that entropy, without editing the repository.

This step is done when the operator can see the exact state-space delta and distinguish structural entropy collapse from cosmetic refactoring on their own code.

## 4. Trace the causal mechanism and decision threshold

Walk the concrete causal chain from representation to runtime or compile-time consequence:

1. Trace how data, ownership, control flow, or failure propagation moves across the touched seam, naming why the previous assumption failed (or would fail under adversarial input, reordering, or scale) and why the surviving invariant holds.
2. Contrast the chosen design against the strongest viable alternative, naming the exact quantitative or structural threshold where the trade-off flips so the operator learns when not to apply the same pattern.

This step is done when the causal chain and flip condition stand on concrete mechanics with zero hand-waving.

## 5. Transfer operator know-how with one falsifiable probe

Close the lesson by converting explanation into active operator judgment:

1. Distill the transferable engineering rule: the early high-entropy smell to spot in future sessions or pull requests, the consumer contract and rejection rule the operator can state upfront, and the offensive or breaking-driven move that resolves it.
2. Pose one concrete counterfactual probe tied to this exact codebase or diff (for example, "If constraint X changed or input Y arrived out of order at `<symbol>`, which invariant breaks first and what representation change prevents it?"). Anything answerable with yes or no fails this bar. If the operator answers in a follow-up turn, verify their reasoning against the code and sharpen any gap.

This step is done when the transferable rule and one non-trivial, codebase-grounded probe are delivered.

## What to hand back

Deliver a tight first-principles briefing in chat: grounded scope, irreducible primitives and constraints in prerequisite order, the real-entropy and offensive/breaking-driven state-space audit on actual code, the causal mechanism with its trade-off flip threshold, the reusable operator heuristic, and one falsifiable transfer probe.
