---
name: frame-product-idea
description: 'Use when a vague or ambitious product idea needs framing into a right-sized requirements-only plan before implementation. Not for executing specified work, judging an external candidate, or refining supplied notes without product decisions.'
---

# Frame product idea

Turn a loose product idea into a minimal `requirements-only` contract separating WHAT the product must do (scope boundaries, success criteria, stable decision IDs) from HOW it is implemented. Read-only plus at most one earned requirements file (or one chat paragraph for small unambiguous asks); route supplied-note polishing to `brainstorm`, answer quick questions directly, and stop on external-option bakeoffs without implementing or testing anything.

## Dialogue, grounding, and ready check

1. Classify upfront from bounded inline reads: keep small unambiguous ideas to one chat paragraph + handoff with zero files or subagents; take the heavier path only when downstream readers need stable decision IDs or the user asks for a file (ask and wait if no idea was supplied).
2. Ask one question at a time only for decisions the repo/context cannot settle; never re-ask settled choices unless live code evidence contradicts them (reopening contradicted choices and dependents immediately). Split sprawling multi-project ideas rather than planning across them.
3. On the heavier path, ground constraints in minimal repo reads, verify every claim against inspected source (dropping uninspected assumptions), and write one Markdown file (HTML only on explicit request) containing goal capsule, scope boundaries, success criteria, and stable decision IDs with zero implementation design.
4. Pass the ready check (every downstream decision has a stable ID, scope + success criteria are explicit, zero implementation choices leaked in; repair or return incomplete on failure), then return the paragraph or plan path, ready-check status, recorded decisions, open questions, and next-action handoff without invoking implementation.
