---
name: learn-foundational
description: 'Use when the operator asks to learn foundational engineering principles, domain know-how, or real entropy-reduction mechanics from an active session, diff, or pull request from first principles, or invokes learn-foundational, learn-me, or learn-human-from-session. Not for a plain status summary: use recap-chat-changes. Not for writing a repository invariant record: use compound.'
---

# Learn foundational

Extract irreducible first principles, causal mechanics, offensive invariants, and real state-space entropy reductions from an active session, local diff, or pull request. Read-only in chat: mutate no files, refs, issues, PRs, or remote state, and skip chronological session storytelling.

## 1. Ground the evidence surface

Read the named PR, commit range, or diff (plus callers and review context), or the current session's engineering changes when unnamed. If neither exists, state the missing input and stop. Strip mechanical churn (generated manifests, lockfiles, formatting); isolate the 1-3 load-bearing representation, invariant, failure-handling, or boundary decisions. If only mechanical churn exists, state that in two sentences and stop. Anchor every claim to exact files, symbols, or diffs, marking external assumptions `ungrounded`.

## 2. Reduce to irreducible primitives

Decompose each decision to governing runtime, hardware, protocol, or mathematical constraints (memory ownership/locality, state-machine totality, happens-before causality, retry idempotency, boundary parsing, blast-radius isolation). Define prerequisites in one sentence before dependent mechanisms, naming genuine mutual cycles explicitly.

## 3. Audit entropy, offensive invariants, and breaking cuts

Evaluate concrete before/after code shapes across three lenses:

| Lens | Code-grounded check |
|---|---|
| Real vs fake entropy | Did the change shrink representable invalid states, branches, lifetimes, and duplicate truth sources, or hide complexity behind wrappers and shims? |
| Offensive invariants | Are untrusted inputs parsed once at boundaries while interior types and fail-fast assertions (`assert`/`panic`) make broken states unrepresentable or fatal instead of masked by defaults and catch-alls? |
| Breaking re-derivation | Did the change re-derive cleanly from consumer contracts and delete obsolete paths atomically, or layer defensive patches onto decaying branches? |

Where defensive residue or shims remain, show the exact first-principles breaking cut in prose/snippets without editing the repo.

## 4. Trace causal chain and flip threshold

Walk how data, ownership, control flow, and failure cross the seam, why the old assumption fails under adversarial input, reordering, or scale, and the quantitative or structural threshold where the strongest alternative wins instead.

## 5. Transfer with one falsifiable probe

Distill one reusable operator rule (high-entropy smell, consumer contract, offensive/breaking cut) and close with one non-yes/no counterfactual probe tied to a concrete symbol in the target (`"If constraint X changed or input Y arrived out of order at <symbol>, which invariant breaks first and what representation change prevents it?"`).
