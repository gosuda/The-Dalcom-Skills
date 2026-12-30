---
name: unslop
description: 'Use when prose is drafted or edited, reviewed for AI tells, or the user asks to remove AI patterns, humanize, or add voice. Offers dedash and detool modes. Not for code debris.'
---

# Unslop

Rewrite prose so it reads cleanly without AI ceremony, preserving every factual claim, modal, negation, prohibition, glossary sense, identifier, and link anchor. Edits prose only (inline paste or named files; VCS/undo rollback, zero code or remote writes). Dedicated EN/KO/FR plain-language or STE rewrites route to `humanizer-plain`/`humanizer-ste`; stale doc trees route to `purge-slop-docs`.

## Modes and 21-check pass

- `full` (default, up to 3 passes per file; applies across English, Korean, and non-English prose by underlying pattern): read full text (`source file missing or empty` stops), inventory load-bearing claims/modals/negations/anchors per section, rewrite against all 21 checks, self-audit ("what makes this obviously AI-generated?"), and restore any cut that alters a prohibition, prerequisite, modal, or negation:
  1-3 Content: cut puffery/promotional clichés, unnamed attributions ("Experts believe"), and trailing `-ing` significance fluff.
  4-5 Language: replace AI buzzwords (`crucial`, `intricate`, `pivotal`, `showcase`, `tapestry`, `vibrant`, etc.) and fancy copulas/forced triads/`Not just X, but Y`.
  6-7 Style: cut stacked em-dashes (`references/dedash.md`), excess colons/bolding, restating bold-label lists, title-case headings, decorative emojis, and curly quotes.
  8-9 Chat & filler: strip chatbot openers/closers/sycophancy and wordy filler (`In order to` -> `To`, `Due to the fact that` -> `Because`, `It is important to note`).
  10-15 Jargon & plain speech: replace abstract metaphor nouns (`substrate`, `vector`, `nexus`, `paradigm`, `flywheel`, `scaffolding`) with concrete mechanisms, split backtracking sentences, prefer active voice, drop weak-verb adverbs, and use plain verbs (`use`, `help`, `if`).
  16 Portability: replace incidental stack nouns in portable docs with neutral mechanisms (`references/detool.md`).
  17-21 Trust & structure: never fabricate quotes, replace "as noted above" with the needed fact, break mechanical paragraph templates, delete meta-process narration, and cut dead qualifiers/litigation history.
- `dedash` (`references/dedash.md`, `default` vs `strict`): classify and replace em-dashes/look-alikes across scope (`scope-empty` stops), surfacing `ambiguous-role` sentences as judgment calls and reporting per-file/aggregate counts.
- `detool` (`references/detool.md`): classify sections (`durable/portable`, `provenance/operational`, `tool-subject`), neutralize incidental tool couplings without losing mechanisms, verify cross-stack readability, and report neutralized vs deliberately kept terms.
