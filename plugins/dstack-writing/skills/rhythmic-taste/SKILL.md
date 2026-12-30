---
name: rhythmic-taste
description: 'Use when the user says "give this rhythm", "vary the structure", or "the sections all read the same". Not for judging an artifact''s overall taste: use taste-audit.'
disable-model-invocation: true
---

# Rhythmic taste

Diagnose flat section cadence across a document and return a per-section structural rhythm constraint in chat. Read-only creative scaffold (zero file/remote writes; route overall quality judgment to `taste-audit`).

## 1. Document mode (default)

1. Extract sections/layers from supplied input or target headings (fail fast and ask if none exist).
2. Measure each section's relative length, sentence/paragraph density, pacing (`tight` to `expansive`), and nesting depth; classify current pattern (`steady pulse`, `monotone`, `crescendo`, `decrescendo`, `syncopated`) and identify adjacent sections collapsing to identical shape.
3. Pick a target pattern fitting document purpose (not proximity to current state) and assign each section length/density, pacing, and nesting so zero adjacent sections share identical structure (if variation is impossible, show raw measurements and ask for replacement sections or pattern).

## 2. Seeded mode (only when user requests random variation)

Require both an explicit user seed and user-supplied random inputs (ask if either is missing; never invent defaults). Run Document mode steps 1-2, hash the seed deterministically to permute inputs and select the primary pattern, and map each permuted input to a section: word/syllable count -> length/density, parenthetical suffix -> nested sub-section, person/event -> high narrative density, concept/place -> wider spacing. Emit disclosed seed, current vs target rhythm, ordered section assignments, and a one-line note that random-input constraints carry zero factual authority.
