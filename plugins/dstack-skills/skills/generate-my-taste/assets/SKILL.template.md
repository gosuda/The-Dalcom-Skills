---
name: "{skill_name}"
description: >-
  Personal taste skill with 5 evidence-derived anchors ({anchor_names}) for prose,
  code, design, and decisions. Modes: audit (verdict + fixes) and anchor (active register).
  Trigger with "{trigger_phrase}", "taste-test", "is this slop?", or "overkill?".
---

# {skill_name}

{posture_statement}
Commit with restraint: parse at boundaries, assert invariants explicitly, and cut ceremonial padding.

Side A (slop): {side_a_summary}
Side B (overkill): {side_b_summary}
Full charter: `references/charter.md`.

## Modes

- `audit` (default; "{trigger_phrase}", "taste-test", "is this slop?", "overkill?", `/{skill_name} audit`): score the artifact across all 5 anchors (`pass` | `warn` | `fail`), cite Side A/B violations, surface inter-anchor tensions, return top-3 fixes, and include a rewrite when requested or brief.
- `anchor` ("shape this before writing", "load taste", `/{skill_name} anchor`): apply the 5 anchors and charter until "stop taste", "normal mode", or compaction, emitting:

```text
/{skill_name} anchor active ({anchor_names}). Side A: {side_a_blocks_short}. Side B: {side_b_blocks_short}.
```

Suspend the register for destructive confirmations, security/data-loss warnings, strict atomic procedures, and direct clarifications.

## Anchors

| Anchor | Influence | Concept |
|---|---|---|
| {anchor_1_name} | {anchor_1_influence} | {anchor_1_concept_short} |
| {anchor_2_name} | {anchor_2_influence} | {anchor_2_concept_short} |
| {anchor_3_name} | {anchor_3_influence} | {anchor_3_concept_short} |
| {anchor_4_name} | {anchor_4_influence} | {anchor_4_concept_short} |
| {anchor_5_name} | {anchor_5_influence} | {anchor_5_concept_short} |

Details and exemplars: `references/anchors.md`.
