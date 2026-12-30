# web.md, vanilla CSS 2026 baseline

HTML and vanilla CSS surface reference (grounded 2026-12-22; re-verify Baseline tiers on https://web.dev/baseline and MDN before production use, especially in browser-conservative environments; Newly -> Widely takes 30 months). Reach for vanilla CSS first; use React only when mutable state crosses surface boundaries (`references/react.md` §1).

## 1. Baseline-2026 CSS features

### 2A. Ship by default (Widely Available or evergreen Newly Available)

- `@container` (Widely 2025-08-14; replaces viewport media queries on reusable components):
  `.card { container-type: inline-size; } @container (inline-size > 32rem) { .card__body { display: grid; grid-template-columns: 12rem 1fr; } }`
- `:has()` (Widely 2026-06-19; replaces JS parent-class toggling):
  `.card:has(:focus-visible) { outline: 2px solid var(--color-accent); } .form:has(input:invalid) .submit { opacity: 0.5; }`
- Native CSS nesting (Widely 2026-06-11; replaces SCSS/Less for nesting alone):
  `.card { padding: var(--space-16); & > .card__title { font-size: var(--type-title); } &:hover { background: color-mix(in oklch, var(--bg) 92%, var(--accent)); } }`
- `color-mix()` & `oklch()` (Widely 2025-11-09; perceptually uniform lightness, replacing HSL/hex variants):
  `--color-accent: oklch(0.62 0.18 256); --color-hover: color-mix(in oklch, var(--color-accent) 88%, var(--color-bg));`
- `subgrid` (Widely 2026-03-15; aligns grandchild tracks without CSS-var plumbing):
  `.grid > .row { display: grid; grid-template-columns: subgrid; }`
- `text-wrap: balance` (Widely 2026-11-13; balances `<=6` lines on `h1, h2, .lede`; never apply to long body paragraphs or use manual `<br>`).
- Same-document View Transitions (Newly Oct 2025; `document.startViewTransition(() => updateDOM())` + `::view-transition-old(root), ::view-transition-new(root)`).

### 2B. Progressive enhancement (`@supports` or fallback required)

- `<dialog>` (Widely 2024-09-14) and `popover` (`<button popovertarget="m">Open</button><div id="m" popover>...</div>`; Newly 2025-01-27, Widely ~Jul 2027; replaces `z-index: 9999` + click-outside JS).
- Anchor positioning (Newly 2026-12-08: Chrome/Edge 157+, Firefox 162+, Safari/iOS 27+ full; partial on 125+/147+/26+): gate behind `@supports (anchor-name: --x)` (`position-anchor: --btn; top: anchor(bottom)`) with plain fixed fallback rather than shipping Floating UI unconditionally.
- Scroll-driven animations (Chrome/Edge 115+, Safari 26+, Firefox 159+ since 2026-10-27): gate `@supports (animation-timeline: scroll()) { .progress { animation: grow linear; animation-timeline: scroll(root); } }` (`IntersectionObserver` fallback, never frame-by-frame `scroll` listeners).

## 3. Tokens, motion bands, OKLCH, and vertical rhythm

```css
:root {
  --color-bg-default: oklch(0.99 0 0);
  --color-text-default: oklch(0.18 0 0);
  --color-text-muted: oklch(0.52 0 0);
  --color-accent: oklch(0.62 0.18 256);
  --color-border: oklch(0.92 0 0);
  --space-4: 0.25rem; --space-8: 0.5rem; --space-16: 1rem; --space-24: 1.5rem; --space-32: 2rem;
  --font-display: 'Geist Sans', sans-serif;
  --font-text: 'Geist Sans Text', sans-serif;
  --motion-fast: 120ms; --motion-normal: 200ms;
  --ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1);
  --ease-out-quint: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --radius-input: 4px; --radius-card: 8px; --radius-modal: 16px;
  --shadow-1: 0 1px 2px oklch(0 0 0 / 0.06); --shadow-2: 0 4px 12px oklch(0 0 0 / 0.10);
  --optical-nudge-text: -0.05em; --optical-nudge-icon: 1px;
}
```

- Motion bands: `~80ms` instant threshold, `100-150ms` press/hover/focus, `200-300ms` panel/tab state, `300-500ms` modal/drawer layout, `500-800ms` hero/page reveal. Exits run `~75%` of entrances; bounce/elastic curves are banned.
- OKLCH & dark mode: tint neutrals `C = 0.005..0.015` toward brand hue, tapering chroma near `L = 0` or `1`. Dark surfaces step lightness `15% / 20% / 25%` at constant hue/chroma (never pure `0%` black); add `+0.05..0.1` optical line-height on light-on-dark prose. Set `color-scheme: dark` on `<html>`, sync `<meta name="theme-color">`, and style Windows dark `<select>` explicitly.
- Rhythm: prose-internal gaps snap to body line-height multiples (`16px * 1.5 = 24px`); component/section layout uses `--space-*` (`4/8/12/16/24/32/48/64`). Commit one 5-step type scale (`xs..xl`) ratio (`1.25`, `1.333`, or `1.5`).

## 4. Layout, forms, touch, safe areas, i18n, and input queries

- Grids: `grid-template-columns: repeat(auto-fit, minmax(280px, 1fr))` + `gap`; mobile-first `min-width` (`640 / 768 / 1024px`) + `clamp()`; `font-variant-numeric: tabular-nums` on numbers.
- Forms: pair `<label for>` (wrapping checkbox/radio + text), `name`, `autocomplete` (`"off"` only on OTP/captcha, never passwords), semantic `type` + `inputmode`, `spellcheck="false"` on IDs/URLs, `…`-suffixed pattern placeholders (never replacing labels), paste always allowed, `beforeunload` on dirty state, submit enabled until request fires (spinner while in flight, inline error + focus first invalid field on failure).
- Touch & safe areas: `touch-action: manipulation`, explicit `-webkit-tap-highlight-color`, `overscroll-behavior: contain` on modals/drawers, `user-select: none` + background `inert` while dragging, desktop-only `autoFocus`. Pair `viewport-fit=cover` with `env(safe-area-inset-*)`. Expand small 24px icon buttons to 44x44pt via `::before { content: ''; position: absolute; inset: calc(var(--space-8) * -1.25); }`.
- Hybrid input & images: size up controls under `@media (any-pointer: coarse)` (catches touchscreen laptops) and gate additive hover under `@media (any-hover: hover)` (never gate actions on hover). Use `srcset` + `sizes` for resolution switching and `<picture>` for art-directed crops; test on real iOS and low-end Android hardware.
- i18n: format via `Intl.DateTimeFormat` / `Intl.NumberFormat` using `Accept-Language` / `navigator.languages` (never IP geolocation); mark brands/code `translate="no"`; budget text expansion (DE `+30%`, FR `+20%`, FI `+30-40%`, ZH `-30%`).

## 5. Forbidden

HSL/RGB/raw hex or px in component CSS; default Tailwind `gray-50..900` ramps; `transition: all`; `system-ui` as primary type system; viewport media queries for container-local layout; JS `scroll` listeners for progress/parallax.
