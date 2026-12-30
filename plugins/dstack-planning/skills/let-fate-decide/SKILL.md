---
name: let-fate-decide
description: 'Use when the user invokes /let-fate-decide to break a tie between valid options with a Tarot draw. Not when instructions are precise, one approach is clearly correct, or the call governs safety, security sign-off, production release, or incident response.'
disable-model-invocation: true
allowed-tools: Bash Read
---

# Let fate decide

Break genuine ties among valid options when invited by drawing one 12-house, 36-card Tarot spread with real cryptographic entropy (`secrets.randbelow()` / `secrets.randbits()`, >100 unordered bits printed in `entropy_bits`; `--seed` is test-only PRNG replay with zero entropy claim) and delivering the card-grounded choice alongside the tool call that acts on it (never as a text-only turn). Consult [references/INTERPRETATION_GUIDE.md](references/INTERPRETATION_GUIDE.md) and [references/TECHNICAL_CONTEXT_LENSES.md](references/TECHNICAL_CONTEXT_LENSES.md).

## Refusals and fail-closed draw

Skip or refuse the draw when: (1) instructions are precise or one option is clearly superior (act directly); (2) the decision is safety, security sign-off, production/release, incident response, or correctness proof (cards may only prioritize investigation order before empirical tests/proofs); (3) the user says not to use Tarot; (4) drawn cards contradict requirements or concrete risks (evidence always wins); or (5) tempted to redraw for a preferred card (strictly one draw per decision point unless the user explicitly asks to redraw once).

Resolve `scripts/draw.py` relative to this `SKILL.md` directory (never cwd) and run:
```bash
python3 "<resolved-script-path>" --content   # or without --content, or --verify
```
`draw.py` verifies all 92 assets (`references/SOURCE-MAP.md`) and deals 12 Houses (1 Major + 2 Minor per house, sequential positions 1..36, 12 distinct Major, 24 distinct Minor, independent upright/reversed flags). Fail closed on non-zero exit, missing assets, or entropy errors: never invent cards, simulate randomness, or interpret bare card names without reading all 12 house and 36 card texts in drawn orientation.

## 12-house synthesis and handback

| House | Domain | House | Domain | House | Domain |
|---|---|---|---|---|---|
| 1 | Self / opening stance | 5 | Creativity / experiment | 9 | Exploration / principle |
| 2 | Resources / constraints | 6 | Practice / execution craft | 10 | Calling / delivery |
| 3 | Communication | 7 | Partnership / integration | 11 | Community / network |
| 4 | Foundations / context | 8 | Transformation / risk & state | 12 | The Hidden / blind spots |

Major Arcana sets house theme; Minor suits add detail (Wands: drive, Cups: collaboration, Swords: analysis, Pentacles: craft; reversed means blocked/internalized/inverted, never "do nothing"). Prioritize Houses 1, 6, 8, 10, and 12 under tight budgets. Return the chosen direction, decisive cards, and caveats paired with the executing tool call (or `Verdict: {option}` + 1-sentence reason / 3 bullets when invoked via `agents/draw.md`).
