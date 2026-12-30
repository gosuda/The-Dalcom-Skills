---
name: generalize
description: 'Use when asked to derive the general rule a request carries as examples instead of a stated rule, then bound it. Not for ambiguity in a stated request: use askme. Read-only.'
---

# Generalize from cases

Derive a bounded general rule from positive/negative examples or a raw data drop without applying it. Read-only in chat; bare ambiguity with no examples routes to `askme`.

## Procedure

1. Inventory the case set (count + each positive and negative/rejected attempt; data drops treat items as positives to propose inferred intent).
2. Decompose cases into observable attributes (never vague impressions), split candidate invariants (in all positives, zero negatives) from incidentals, and draft 2-4 rival 1-sentence rules ordered narrow to broad that cover all positives and zero negatives (dropping and naming killed rivals).
3. Pick a real discriminator item in the user's material where surviving rivals disagree; settle it via codebase search/read/LSP first, asking one single-select human probe with `(Recommended)` only when evidence cannot decide.
4. Emit the generalization contract (or fenced `generalization/v1` YAML if requested): marked case set, surviving rule (or open rivals if probe stays unanswered), invariant vs discarded attributes, explicit boundary + nearest excluded neighbor, probe resolution, and data-drop intent proposal. Stop without editing files.
