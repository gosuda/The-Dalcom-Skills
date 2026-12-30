---
name: copywriting
description: 'Use when asked to write or fix product/marketing copy, landing pages, UI strings, brand voice, AI tells, an end-of-article CTA, or a hook/lede. Not for whole articles.'
---

# Copywriting

Write or fix product and marketing copy in `page`, `cta`, or `hook` mode. Infer mode without asking unless overridden:

| Mode | Scope | Writes |
|---|---|---|
| `page` | Homepages, landing/pricing/feature/about pages, product copy, UI state strings, `VOICE.md`, AI-tell cleanup | Working-tree copy/voice files (VCS rollback; zero remote mutation) |
| `cta` | End-of-article, essay, or newsletter call to action | Chat only |
| `hook` | Long-form lede, hook, or accroche | Chat only |

Never invent numbers, testimonials, stats, or quotes; emit `[PLACEHOLDER: add proof: stat / testimonial / example]` instead.

## Page mode

1. Branch: existing copy in files/chat -> `fixing`; none -> `writing`; bare "improve this" with no target -> ask once.
2. Settle 4-field brief (`Page purpose`, `Audience`, `Product`, `Traffic source`). Infer missing fields marked `[inferred]` and proceed unless copy ships unreviewed this turn or conflicting goals require completely different copy.
3. Resolve voice from first hit: (1) `VOICE.md`/`BRAND.md`/`docs/voice.md` (authoritative, including locale/spelling and deliberate signature words), (2) shipped repo copy, (3) product category norm. Keep brand voice constant while adapting tone to reader state (frustrated, confused, confident, cautious, successful). Offer `VOICE.md` only when absent and needed (3-5 principles from shipped copy, adjectives, realistic near-miss Do/Don't pairs, "X, not Y" boundary, locale/house words).
4. Route rules:
   - UI state/action strings -> `references/product-state-strings.md` exclusively.
   - Marketing copy -> `references/frameworks-and-pages.md` (`Why/How/What` for cold traffic, `Benefit not feature`, `Show don't tell`, `CTA clarity`, `PAS`).
5. Execute branch:
   - `writing`: draft structurally distinct options (`A/B/C` for pages/heroes with headline + subhead + CTA; `A/B` for single strings), self-audit and rewrite any failing option before showing, recommend one in one sentence, and give one edit note per runner-up.
   - `fixing`: lock posture (`Point edit` on named line/section only; `Restoration` preserving strong existing voice while fixing named faults; `Rebuild` for generic/contradictory copy). Read all in-scope copy files (ask if unclear) and state `[User] can now [do X] without [old pain]` (stop `blocked` if unresolvable). Run `references/ai-patterns.md` first when removing AI tells (fixing all P0/P1 hits outside the 3-7 flag budget), then run `references/sweeps.md` in order (applying hyphenation silently). Flag the 3-7 highest-impact weaknesses (one non-stacked label per span: `[WHAT-NOT-WHY]`, `[FEATURE-NOT-BENEFIT]`, `[TELL-NOT-SHOW]`, `[VAGUE]`, `[PASSIVE]`, `[VOICE-DRIFT]`, `[PAIN-NOT-NAMED]`, `[DEAD-WEIGHT]`, `[JARGON]`, `[NO-PROOF]`, `[WEAK-CTA]`, `[STATE-COPY]` + rule ID, `[AI-ISM]` + type), cut word count aggressively, and return before/after diffs with one-sentence rationale plus summary (count, top pattern, confidence).
6. Hard gates on every emitted line:
   - Zero banned words (unless documented in brand voice): delve, leverage (verb), robust, seamless, holistic, paradigm, game-changing, cutting-edge, innovative, synergy, revolutionary, effortless, world-class, powerful, showcase, unlock, and unearned "simple" claims.
   - Zero em dashes, en dashes, `--`, or spaced hyphens in headings or body; zero prompt-phrasing echo; concrete user specifics preserved (`fixing` branch must keep every "Before" fact/number/link and revert purely cosmetic churn).

## Cta mode

Load `references/cta-playbook.md`.
1. Interview missing inputs one at a time (`2-4` options each): article context, single primary objective (push back on multi-objective splits; if insisted, deliver single-primary + flag competing goals as anti-patterns), audience/relationship, funnel stage, and mechanism (skip mechanism prompt for skeptical/repeat readers -> value-only). Stop `blocked` if core inputs or valid archetype mapping fail.
2. Map via decision tree, compose exact playbook recommendation in the article's language and formality (`tu`/`vous`, `du`/`Sie`, keeping template headings in English), list 2-3 contrarian failure modes, and offer 2-3 follow-ups.

## Hook mode

Load `references/hook-catalog.md`.
1. Confirm topic, audience, language (`EN`/`FR`/both), length, and venue (ask if material fields are missing; carry any user draft as `Option 0`).
2. Select 3-4 hooks spanning distinct levers (at least one intellectual, one sensory, one reader-direct; stop `blocked` if `<3` distinct levers fit) and write `A`/`B` angle variants per hook using concrete nouns/dates/verifiable facts, cold-checked so sentence 1 forces sentence 2 and culled against catalog anti-patterns.
3. Present in catalog format and wait for user pick (`more`/`none` -> 3 new techniques; `blend` -> 1 combined check-in), then state in one sentence what the chosen hook commits the opening paragraphs to deliver.
