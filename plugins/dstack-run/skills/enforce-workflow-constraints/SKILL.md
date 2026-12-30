---
name: enforce-workflow-constraints
description: 'Use when any bounded workflow starts or reaches an action, path, proposal, or merge boundary. Refuses rather than default-allow on an unreadable constraint set.'
disable-model-invocation: true
---

# Enforce workflow constraints

Gate every workflow action, path, proposal, and merge boundary in chat against an explicitly loaded constraint set (`permit`, `narrow`, or `refuse`). Fail closed: missing, unreadable, ambiguous, or schema-invalid constraints always refuse and never default-allow. Read-only: mutate zero files, state, or remotes.

## Boundary validation and evaluation order

1. Load the constraint set before the first action (and reload whenever it may have changed). Refuse immediately with the exact reason if missing, unreadable, or ambiguous.
2. Validate boundary schemas upfront before evaluating anything: enforce fixed action sets (rejecting unknown actions with the allowed set) and gate schemas (pinned version, typed deny/allow lists, finite numeric caps; rejecting with exact field and violated rule).
3. At every boundary, evaluate `deny rules -> size caps -> allow rules` (first hit decides; `*` matches dot-names; empty path sets satisfy allow rules). Permit only when all constraints pass, narrow when a narrower compliant step exists, or refuse with recorded reason in chat so the refused action halts.
