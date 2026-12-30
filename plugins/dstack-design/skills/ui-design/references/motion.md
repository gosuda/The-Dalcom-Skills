# motion.md, cross-runtime motion ref

Cross-runtime motion reference across Web, React, TUI, and Desktop (grounded 2026-12-22). Load when motion spans runtimes; single-runtime work uses its surface file (`web.md`, `react.md`, `tui.md`, `desktop.md`).

## 1-3. Budget, timing bands, curves, materials, and stagger

- Budget: one intentional animated focal transition per state change; everything else holds steady.
- Perceptual bands: `~80ms` instant floor, `100-150ms` press/hover/focus, `200-300ms` panel/tab state, `300-500ms` modal/drawer layout, `500-800ms` page/hero entrance; exits run `~75%` of entrances.
- Commit one curve per surface (bounce/elastic banned): `--ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1)` (default), `--ease-out-quint: cubic-bezier(0.22, 1, 0.36, 1)`, `--ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1)`.
- Materials: default to GPU-composited `transform` and `opacity` (never animate layout-reflowing `width`/`height`/`top`/`left`/`margin`/`padding`; use `grid-template-rows` + FLIP instead). Bound atmospheric `filter`/`backdrop-filter`, `clip-path`/masks, and `box-shadow` to isolated regions verified at 60fps.
- Stagger: `animation-delay: calc(var(--i, 0) * 50ms)`, capping total stagger `<=500ms` (for `>12` items, tighten step to `30ms` or stagger first 8 and fade the remainder together).

## 4-7. Runtime specifics

- Web: explicit `transition: transform 200ms var(--ease-out-quart), opacity 200ms var(--ease-out-quart)`; View Transitions (Chromium 111+, Safari 18+, Firefox 144+); `animation-timeline: scroll()` (115+ / 26+ / 159+); set `transform-box: fill-box; transform-origin: center` on `<g>` for SVG element-center transforms; apply `will-change` only immediately before/during animation and unobserve one-shot `IntersectionObserver` triggers.
- React (`react.md §6`): `<ViewTransition>` + `addTransitionType()` (stable in React `19.3+`), `name` reserved for shared-element morphs, layout measurements confined to `useLayoutEffect`.
- TUI: budget in frames (`~30fps` realistic ceiling on Kitty/WezTerm/Ghostty/Alacritty; higher latency on iTerm2/Windows Terminal). Bubble Tea v2 Cursed Renderer (Feb 2026) partial-redraws `~10x` faster than v1; Ratatui and Textual are immediate-mode (cut per-frame work). Restrict TUI motion to 1-char spinners, single-line progress bars, and flicker-free focus highlights; omit motion if redraws tear.
- Desktop: keep durations/curves in tokens on retained-mode runtimes (Tauri, Slint, Iced) and use `ctx.animate_value_with_time()` on immediate-mode `egui`. Wire OS reduced-motion manually in-app: Tauri `matchMedia('(prefers-reduced-motion: reduce)')`; Slint `1.19+` auto-honors Windows/Android (gate manually elsewhere); Iced `0.14` requires reading OS preference via platform API into app state.

## 8-9. Reduced motion and perceived performance

~35% of adults 40+ report vestibular sensitivity: `@media (prefers-reduced-motion: reduce)` must kill large-area parallax, zoom, autoplay, and page slides (`animation/transform/transition: none !important`), swap modal/panel entrances to a `120ms` opacity crossfade, and leave subtle non-vestibular state feedback (focus rings, hover, press) intact.

Perceived speed: hit `<=80ms` on micro-feedback; convert passive waits into active progress via preemptive transitions/skeletons, streaming early content, and low-stakes optimistic UI (never optimistic on payments/destructive ops); use `ease-out` on entrances, `ease-in` on completions, and brief intentional pacing only when instant complex analysis reads as untrustworthy.
