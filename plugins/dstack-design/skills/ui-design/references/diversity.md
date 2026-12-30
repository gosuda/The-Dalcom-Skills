# Diversity

Combine all six techniques below to defeat RLHF centroid collapse (skipping any layer re-anchors candidates to preset slop; counts and temperatures are tuned defaults).

## §1. Verbalized sampling (arXiv 2510.01171; ~1.6-2.1x creative diversity gain)

1. Generate `N = 4..6` directions (`<4` stays centroid-bound; `>6` repeats) with self-estimated prior probabilities (`0.0..1.0`) ranked descending.
2. Inverse sampling rule (load-bearing): the top-ranked highest-probability candidate IS the RLHF centroid/slop—drop it and retain the lower-probability `K = N - 1` survivors (often the lowest-probability survivor with a real taste anchor is sharpest; `<0.05` without a defensible anchor is noise; if probabilities cluster within `~0.1`, re-prompt to spread the distribution or re-run naming the dropped centroid as forbidden). Works even when only 1 final direction is needed.

Prompt template:
```text
Generate 4 distinct visual directions for <surface>.
For each, name 1-2 taste anchors and rate the probability you would have generated it WITHOUT this prompt (0.0 to 1.0).
Rank descending. Drop the highest-probability centroid; evaluate the remaining K=3.
```

## §2. Same-pass actor-critic per survivor

In the same generation pass, write three surface-specific tests per survivor:
- Weakness: what is fragile for this audience?
- Contradiction: what conflicts with the surface's goal?
- Oversight: what requirement or brand/a11y constraint does it miss?

Keep only candidates where all three are concretely answered AND the weakness is acceptable (re-run if all three say "none" or repeat generic filler like "may not appeal to all users").

## §3. Opposing persona injection

Bind each candidate to genuinely opposed studio/system registers (never cluster 3 "clean SaaS" cousins like Linear + Vercel + Stripe; shift actual tokens, type, and density rather than pasting a persona label over purple gradients):
- Examples: Linear (velocity monochrome + 1 accent) vs Are.na (archival raw system-font) vs Stripe (warm editorial display on transactional UI) vs Read.cv (hard-border mono neo-brutalism) vs Rosé Pine (muted semantic TUI roles) vs Swiss grid vs Editorial print. Draft fresh audience-trusted studio personas rather than recycling one fixed list.

## §4-§6. Two-pass temperature, "unlikely good" reframe, and anti-patterns

- Two-pass temperature (where configurable; else keep both stages distinct, or `0.9` single-temp compromise): `1.2` (`1.0..1.3`; `1.5+` goes incoherent) on the VS direction pass AFTER naming the centroid; `0.7` (`0.5..0.8`; `<0.5` parrots the prompt) on token/code execution.
- "Most unlikely good" reframe (apply after VS if survivors still cluster; drop diversity and commit directly when constraints leave only one valid direction): ask for *"the most unlikely AND defensible direction a typical AI assistant would not propose first."*
- Anti-patterns (never substitute for the 6-layer stack): (1) naive `temp=1.5` without VS, (2) "be creative/original" prompts (RLHF no-op), (3) single-shot multi-aesthetic Frankenstein mashes, (4) unbanned purple/Space Grotesk/Geist defaults (`anti-slop.md §3`), (5) VS without actor-critic.
