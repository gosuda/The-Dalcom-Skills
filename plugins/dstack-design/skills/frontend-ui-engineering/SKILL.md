---
name: frontend-ui-engineering
description: 'Use when asked to build or modify production-quality components, layouts, state, and pages with WCAG 2.1 AA and real content. Not for token-system design.'
---

# Frontend UI engineering

Build or update local user-facing UI components, layouts, and pages grounded strictly in the project's existing design tokens, real copy/data, mobile-first breakpoints, and keyboard/screen-reader accessibility (local working-tree files + colocated tests/types only, VCS rollback; route token-system creation/slop-charter persistence to `ui-design`).

## Token discipline, component/state bounds, and seven-gate verification

1. Bound the exact file write list and require four prerequisites before coding: target paths, project design tokens (spacing, semantic colors, type scale, radius—halt and ask if absent, never invent raw hex or off-scale px), responsive breakpoints (`320px`, `768px`, `1024px`, `1440px` or project scale), and real copy/data shapes (zero `lorem ipsum`). Study `2-3` trusted reference screens when establishing visual hierarchy without copying third-party branding, and reject AI-slop defaults (purple/indigo gradients, `rounded-2xl` everywhere, uniform padding/card grids, unrequested layered shadows).
2. Keep components `<~200` lines with single responsibility, separating data-fetching/state containers (`loading` `aria-busy="true"` skeletons, `error`, `empty` states) from pure presentational views. Pick the narrowest state owner (`local` -> lifted parent for `2-3` siblings -> `Context` for theme/auth/locale -> `URL` for shareable filters/pagination -> server-state cache -> global store last; never prop-drill `>3` levels).
3. Use native `<button>`, `<a href>`, `<input>` + `<label htmlFor>` first (`role`/`tabIndex`/Enter+Space/`aria-label` only when unavoidable), manage modal focus traps and reveal focus, pair color cues with text/icons, and pass all seven checks before claiming done (`0` console errors, full keyboard `Tab` order, screen-reader labels/structure, all breakpoints intact, loading/error/empty states rendered, `100%` token-backed values, `0` axe/devtools a11y warnings, `>=4.5:1` / `>=3:1` contrast).
