---
name: articulate
description: 'Use when the user knows what they mean but cannot express it completely or clearly. Not for discovery, ideation, or style-only editing: use unslop for style.'
disable-model-invocation: true
---

# Articulate

Express the user's thought, notes, or rough draft in the smallest complete audience-ready statement without adding unstated facts, rationale, or scope. Read-only in chat unless the user explicitly asks to overwrite a file.

## Procedure

1. Extract the invariant core in one sentence; if too fragmentary to state a core, ask for one sentence of context and stop.
2. Use only supplied material and user-confirmed session context (perform zero external research to fill gaps).
3. Convert every unsupported detail or unsettled fork into an explicit blank, bounded alternative set, or single clarifying question.
4. Draft the tightest audience-ready statement preserving original scope, identity, confidence, and modality, then strip any invented goal, reason, or upgraded certainty.

Output the statement, followed by `Unresolved:` only when blanks or forks remain. Route adjacent jobs elsewhere: `askme` (requirements discovery), `ideate-multiple-agents` (option generation), `generalize` (rule induction), `unslop` (polishing already-complete prose).
