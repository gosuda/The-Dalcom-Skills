---
name: complexity-grill
description: 'Use when ranking true qualitative root causes of code or design complexity before consulting numeric metrics. Read-only; not for source edits.'
---

# Complexity grill

Read-only root-cause complexity audit (zero mutations). Inspect the bounded region (narrowing explicitly if oversized), enumerate qualitative entropy sources with `path:line` and forced maintenance/reasoning cost (representable invalid states, hidden/synchronized mutable state, coupling blocking independent edits, leaky seams, special-case branches, defensive interior clutter, indirection exceeding hidden work), and rank strictly by forced effort with root causes above downstream symptoms—consulting numeric metrics only as optional post-ranking footnotes.
