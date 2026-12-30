# paradigms.md, five visual paradigms

Grounded 2026-10-30. Commit one paradigm per surface (mixing two on one surface is a multi-paradigm slop tell; paradigms may differ across distinct surfaces like a brutalist marketing site paired with a post-minimalist app).

## §0. Register x paradigm matrix

Land **register** (Brand: design IS the product -> committed/full palette; Product: design SERVES the product -> restrained `<=10%` single accent) and **color strategy** from task cue -> focused route -> project context before picking:

| Paradigm | Register | Surface fit | Motion | Spacing / density |
|---|---|---|---|---|
| Post-minimalism (default) | Product | Operator tools, dashboards, dev platforms, B2B SaaS | 120-200ms `ease-out` (`opacity`/`transform` only) | `4/8/16`, `lh 1.4-1.5`, tight 2-3x density |
| Neo-brutalism | Brand | Creator, indie, anti-corporate D2C | `<=100ms` `linear` or `none` | `16/24/48`, `2-4px` black borders, `lh 1.3-1.5` |
| Glassmorphism (guest only) | Brand / OS | Single floating overlay over rich opaque/photo host | 300-400ms `ease-in-out` (`opacity`/blur, never `transform`) | Inherits host, `1.5-2x` inner padding |
| Material 3 Expressive | Ambipolar | Android, Compose, Google Workspace | 200-300ms emphasized `cubic-bezier(0.05, 0.7, 0.1, 1)` | `4/8/16/24`, `lh 1.5`, `48dp` targets |
| Fluent 2 | Product | Microsoft/Windows/Office/Teams ecosystem | 167ms standard + Connected Animations | `4/8/16`, `lh 1.5`, `12-16px` backplates |

## 1. Post-minimalism (DStack default)

- Failure mode: naive grey-on-grey abdication with zero defended accent or type commitment (`create-next-app` look).
- Starter OKLCH: `--bg: oklch(0.99 0 0); --fg: oklch(0.15 0.003 246); --muted: oklch(0.68 0.004 250); --accent: oklch(0.66 0.13 38); --border: oklch(0.88 0.002 0);`
- Type & anchors: optical-size Display/Text pair (`Inter Display`/`Inter Text` [Linear] or `Geist Sans`/`Geist Sans Text` [Vercel] when explicitly anchored, else non-reflex-reject families) + `Geist Mono`/`JetBrains Mono`; Stripe docs editorial accent.

## 2. Neo-brutalism

- Failure mode: reads as broken CSS on enterprise B2B portals or hollow corporate cosplay.
- Starter OKLCH: `--bg: oklch(1 0 0); --fg: oklch(0 0 0); --block-1: oklch(0.65 0.12 165); --block-2: oklch(0.71 0.15 29); --border: oklch(0 0 0);`
- Type & anchors: heavy coarse display/mono (`Departure Mono`, or homage-defended `Space Mono`/`IBM Plex Mono Bold`) against plain neutral body sans. Anchors: Read.cv, Gumroad, pre-2023 Vercel blog.

## 3. Glassmorphism

- Failure mode: glass-on-glass fog (`references/anti-slop.md` §1); never use as host paradigm or stack multiple glass layers.
- Starter OKLCH: `--surface-base: oklch(0.15 0.003 246); --glass-tint: oklch(0.9 0.01 250 / 0.10); --glass-border: oklch(0.9 0.008 250 / 0.20); --accent: oklch(0.66 0.13 38);`
- Type & anchors: inherit host/platform (`SF Pro`, `Segoe UI Variable`). Anchors: Apple visionOS, macOS Notification Center, Windows 11 Mica.

## 4. Material 3 Expressive

- Failure mode: uncustomized stock M3/Compose defaults without opinionated HCT seed + shape overrides (`references/design-systems.md` §5).
- Starter OKLCH: `--md-sys-primary: oklch(0.65 0.20 38); --md-sys-secondary: oklch(0.70 0.15 90); --md-sys-tertiary: oklch(0.68 0.18 135); --md-sys-surface: oklch(0.98 0.002 100); --md-sys-on-surface: oklch(0.10 0.004 280);`
- Type & anchors: variable optical-size commitment (`Roboto Flex` / `Google Sans Text`); container transforms. Anchors: Pixel UI, Google Workspace 2026. (Note: M3 tokens can adopt Fluent luminosity-aware shadow overrides cleanly.)

## 5. Fluent 2

- Failure mode: "Office in the browser" when luminosity-aware shadows are pasted outside Microsoft/Segoe/backplate contexts.
- Starter OKLCH: `--fluent-bg: oklch(1 0 0); --fluent-fg: oklch(0.10 0.002 280); --fluent-accent: oklch(0.568 0.167 251); /* #0078D4 platform exception */ --fluent-backplate: oklch(0.95 0.003 100); --fluent-stroke: oklch(0.88 0.002 0);`
- Type & anchors: `Segoe UI Variable Display` + `Segoe UI Variable Text` + `Cascadia Code`. Anchors: Office 2026, Teams.

Diagnostic: if reading the chosen paradigm name aloud against the built surface feels glued-on, re-pick the paradigm before re-decorating (`references/soul.md` §4, `references/anti-slop.md` §3).
