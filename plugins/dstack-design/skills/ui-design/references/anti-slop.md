# anti-slop.md, taste anchors and ban-lists

Companion depth for `ui-design/SKILL.md` (grounded 2026-08-31; Krebs Mar 2025 500-Show-HN survey, Sailop Top-10k AI-sites scan, SiteCritic).

## 1. Slop tells, meta-checks, absolute bans, and CJK tells

Primary tells and required counters:
- Purple-blue gradient (`#6366f1 -> #8b5cf6`): use one solid custom OKLCH accent.
- Lone `Inter` or `system-ui` type stack: commit a defended Display + Text pair from a taste anchor.
- Centered hero + 3-column equal card grid (shadcn preset silhouette): use asymmetric grid with one optical-alignment override.
- Global glassmorphism, uniform `rounded-lg`, or uniform `shadow-md`: reserve glass for at most one floating overlay over opaque ground; tier radii (`4px` input / `8px` card / `16px` modal) and 3 z-role elevation tokens.
- `transition: all`: list explicit composited properties (`opacity 120ms ease, transform 120ms ease`).
- Stock Tailwind/Material palette (`blue-500`, `slate-500`), colored card borders, or production emoji icons (`🚀`): derive 4-6 OKLCH swatches, group via negative space, and ship real SVG icons (Lucide/Phosphor/Radix).

Meta-checks (must pass all three): (1) Brand register: nobody says "AI made that" (sparks "how was this made?"); (2) Product register: category power users (Linear/Figma/Raycast/Stripe) trust every control without friction; (3) Category-reflex check: theme/palette cannot be guessed from vertical clichés (observability != dark blue, healthcare != white+teal, finance != navy+gold, crypto != neon/black).

Six rewrite-or-die bans: (1) side-stripe accent borders (`border-left/right > 1px`), (2) `background-clip: text` gradient text, (3) decorative default glassmorphism, (4) big-number hero-metric gradient cards, (5) endless identical icon+heading+text card grids, (6) modal-first lazy UX instead of inline/progressive flows.

Cross-CJK bans (`cjk.md §8`): synthetic CJK italics (`use text-emphasis`/weight), CJK `letter-spacing` (use `palt`/`halt`), wrong-locale glyphs without `lang` (`边/邊/辺`, `直/骨/黄`), missing CJK fallback on Tailwind v4, `hyphens: auto`, `Pretendard` placed before `-apple-system`, plus cultural cosplay (JP sakura/washi/Hinomaru-red, CN Lunar-New-Year red+gold/calligraphy body/ink-wash/dragons, KR K-pop pastel+serif or dancheong primary).

## 2-3. Overkill compensation and counter-techniques

Reject overcorrection slop: decorative SVG sprite spam, per-section rainbow gradients, `* { animation: ... }` motion noise, multi-paradigm mashes (brutalist shadow + glass blur + M3 pill), and noise-texture overlays masking thin copy.

Counter-techniques:
1. Second-order bans: banning `Inter` also bans reflex fallbacks (`Space Grotesk`, `Geist`, `Manrope`) unless homage-defended; banning purple-blue gradients also bans pink-orange/teal-cyan; banning `slate-500` also bans `zinc/gray/neutral-500`; banning uniform `rounded-lg` also bans uniform `rounded-xl/2xl`; banning global glass also bans global neumorphism/mesh gradients.
   Default reflex-reject font list (2026-04-28; require explicit historical/homage defense): `Fraunces`, `Newsreader`, `Lora`, `Crimson [Pro/Text]`, `Playfair Display`, `Cormorant [Garamond]`, `Syne`, `IBM Plex [Mono/Sans/Serif]`, `Space [Mono/Grotesk]`, `Inter`, `DM [Sans/Serif Display/Serif Text]`, `Outfit`, `Plus Jakarta Sans`, `Instrument [Sans/Serif]`.
2. Anchor on 1-2 named production exemplars (§4), commit `~2-3x` default LLM density, add one deliberate grid asymmetry per page, derive 4-6 OKLCH tokens, and enforce bans via Stylelint / DTCG lints.

## 4. Extracted taste-anchor tokens

| Exemplar | Primary OKLCH | Accent OKLCH | Heading / Body / Mono | Base | Signature & Source |
|---|---|---|---|---|---|
| Linear | `oklch(0.139 0.003 246)` | `oklch(0.567 0.159 275)` | Inter Display / Inter Text / system mono | 4px | Velocity density, `#5E6AD2` interactive indigo (`linear.app`) |
| Stripe | `oklch(1 0 0)` | `oklch(0.521 0.268 277.4)` | Tiempos Headline / Söhne / Source Code Pro | 8px | Editorial display + transactional UI, `#533AFD` (`stripe.com`) |
| Vercel | `oklch(0 0 0)` | `oklch(0.573 0.214 258.2)` | Geist Sans / Geist Sans Text / Geist Mono | 4px | Monochrome black + `#0070F3` accent (`vercel.com`) |
| Anthropic | `oklch(0.982 0.005 95)` | `oklch(0.66 0.13 38)` | Tiempos Headline / DM Sans / DM Mono | 8px | Cream `#FAF9F5` + clay `#D97757` + `#141413` (`anthropic.com`) |
| Things 3 | `oklch(0.95 0 0)` | `oklch(0.865 0.177 90)` | SF Pro Display / SF Pro Text / SF Mono | 8px | AppKit materials, dark `~0.18`, `#FFCC00` (`culturedcode.com/things`) |
| Rosé Pine | `oklch(0.213 0.025 291)` | `oklch(0.776 0.095 305)` | TUI / terminal mono | n/a | Main/Moon/Dawn; `#191724` + `#C4A7E7` (`rosepinetheme.com`) |
| Helix | `oklch(0.305 0.078 310)` | `oklch(0.713 0.155 29)` | TUI / terminal mono | n/a | Midnight `#3B224C` + apricot `#F47868` (`github.com/helix-editor/helix`) |
| Radix Colors | `oklch(0.991 0 90)` | `oklch(0.544 0.191 267)` | 31 x 12-step P3/alpha token scales | n/a | `1` bg, `9` solid, `12` high-contrast fg (`radix-ui.com/colors`) |
| Fluent 2 | `oklch(1 0 0)` | `oklch(0.568 0.167 251)` | Segoe UI Variable / Cascadia Code | 4px | Backplate luminosity shadows, `#0078D4` (`fluent2.microsoft.design`) |
