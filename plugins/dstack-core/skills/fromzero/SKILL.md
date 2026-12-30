---
name: fromzero
description: 'Use when discarding a committed greenfield attempt to restart on a fresh branch from verified requirements only. Not for primitive design decomposition: use from-first-principles.'
---

# Fromzero

Replace a committed greenfield attempt with a clean pad carrying only evidence-backed requirements while keeping the prior attempt reachable in Git history. Explicit user request only; zero remote writes.

1. Verify a clean working tree (`git status`); stop if uncommitted or untracked work exists.
2. Filter requirements strictly to items with verified citations (passing test, gate output, schema, or explicit user defect), recording discarded speculative scope.
3. Create a fresh local branch from the committed attempt, list the exact tracked paths to clear, and remove only those tracked paths.
4. Build the new implementation from the verified requirements alone with offensive boundary parsing, fail-fast invariants, and zero compatibility baggage from the discarded attempt.
