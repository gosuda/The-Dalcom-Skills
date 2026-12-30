---
name: codebase-design
description: 'Use when codebase-wide design or refactoring needs a cut-first decision before adding structure. Not for classifying wrappers in chat (use tasty-abstraction), module interfaces/ports (use architect), or directory moves (use organize-directories).'
---

# Codebase design

Run cut-first codebase design in the parent agent (spawn no subagent):

1. Prove deletion and general-case folding cannot solve the problem before adding any file, helper, flag, or branch.
2. Compare callers with vs without the proposed structure: allow at most one deep boundary hiding a volatile decision; ban pass-through wrappers, forwarding barrels, compatibility shims, and single-implementation ports.
3. Keep static call graphs direct and domain-named; forbid `utils`, `helpers`, `manager`, and `core` buckets, and cut over in-scope callers atomically.
4. Stop as soon as 1-3 plain files with offensive boundary parsing and fail-fast invariants satisfy the contract.
