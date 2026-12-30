---
name: sharpen
description: 'Use when a task or prompt needs to become deeper rather than bigger by adding domain-expert practices, rawer primary sources, concrete methods, and independent verification before rewriting the prompt. Not for clarifying ambiguity or executing the task.'
---

# Sharpen

Rewrite a user task prompt into a deeper, craft-grounded version of the exact same scope (rawer primary inputs, domain-specific methods/tools, independent verification) without adding extra features or deliverables. Read-only (inspect referenced local context only to name real paths/tools; execute the task afterward only if the user explicitly requested execution in the same turn).

## Four-question domain analysis and prompt rewrite

1. Halt and ask one question if no task prompt was supplied; state unverified workspace assumptions plainly rather than inventing paths, commands, or metrics.
2. Answer four domain-specific questions inside original scope: (1) what an experienced practitioner would do here that the prompt omits; (2) the rawest primary material to inspect instead of summaries; (3) concrete domain methods, measurements, and tools to apply (including boundary validation, fail-fast invariants, and direct in-scope cutovers on code tasks); and (4) an independent external check proving the result works.
3. Rewrite the prompt embedding all four answers, stripping vague quality adjectives and any scope expansion, routing experiment-settleable forks to measurement/prototyping, and leaving subjective product/preference forks explicitly to the human.
4. Return the 4 numbered analysis items followed by one copy-ready rewritten prompt block (proceeding to execute within original scope/authority only when same-message execution was explicitly requested).
