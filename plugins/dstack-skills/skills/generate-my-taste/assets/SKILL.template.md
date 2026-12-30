---
name: "{skill_name}"
description: >-
  Personal taste skill, 5 evidence-derived anchors ({anchor_names}) for prose,
  code, design, and decisions. Two modes: audit judges an artifact against the
  two-sided charter; anchor loads the taste register before producing. Trigger
  with "{trigger_phrase}", "taste-test", "is this slop?", or "overkill?".
# auto-invoke: explicitly permitted, generated taste skills auto-invoke like the generic taste skill
---

# {skill_name}

Encode observed taste across 5 evidence-derived anchors and a two-sided charter separating centroid slop (Side A) from ceremonial overkill (Side B).

## Posture

{posture_statement}

Commit with restraint: parse at boundaries, assert invariants explicitly, cut ceremonial padding, and reject both non-committal slop (Side A) and compensatory abstraction towers (Side B).

## Modes

Auto-detect from phrasing (`/{skill_name} audit` or `/{skill_name} anchor` always overrides):
- `{trigger_phrase}`, `is this slop?`, `overkill?`, `taste-test`, `audit this`, `review for taste`, or unmatched phrasing -> `audit`.
- `shape this before writing`, `load taste`, `anchor mode`, `before I write` -> `anchor`.

## Two-sided charter

- Side A (slop): {side_a_summary}
- Side B (overkill): {side_b_summary}

Full charter: `references/charter.md`.

## Anchors

| Anchor | Influence | Concept |
|---|---|---|
| {anchor_1_name} | {anchor_1_influence} | {anchor_1_concept_short} |
| {anchor_2_name} | {anchor_2_influence} | {anchor_2_concept_short} |
| {anchor_3_name} | {anchor_3_influence} | {anchor_3_concept_short} |
| {anchor_4_name} | {anchor_4_influence} | {anchor_4_concept_short} |
| {anchor_5_name} | {anchor_5_influence} | {anchor_5_concept_short} |

Full exemplars: `references/anchors.md`.

## Audit output shape

1. Target identifier or terse quote.
2. 5-anchor table: `Anchor | Verdict (pass/warn/fail) | Side A/B citation | Concrete fix`.
3. Inter-anchor tensions when fixes conflict (never hidden).
4. Ranked `Top-3 fixes` (plus revised artifact when requested or brief).

## Anchor mode output shape

```text
/{skill_name} anchor active.
Anchors: {anchor_names}.
Side A blocks: {side_a_blocks_short}.
Side B blocks: {side_b_blocks_short}.
Persistence: best-effort until "stop taste", "normal mode", or compaction.
```

## Auto-clarity exception

Pause the register during destructive confirmations, security/data-loss warnings, order-sensitive procedures, and direct clarification questions; resume immediately afterward.
