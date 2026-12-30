# react.md: React 19.3.1 + Tailwind v4 + shadcn v4

Grounded 2026-12-22 (`react 19.3.1`, React Compiler `1.0` [2025-10-07], Tailwind CSS `4.3.x`, `shadcn` CLI `4.24.x`). Use vanilla CSS first (`references/web.md`); use React only when mutable state crosses surface boundaries.

## 1-2. React 19.3 surface and React Compiler

- RSC default (in RSC frameworks/bundlers): Server Components ship zero client JS and take no directive; push `'use client'` to interactive leaf components (never root layouts/pages). `'use server'` marks Server Actions only.
- Mutations & forms: pair `'use server'` actions with `useActionState(fn, initialState, permalink?)` from `'react'` (replaces deprecated `ReactDOM.useFormState`), `useFormStatus()` from `'react-dom'` inside a child of `<form>`, and `useOptimistic(state, updateFn)` from `'react'` for automatic rollback on error (never `useEffect` data-fetching or manual rollback mirrors).
- React 19 ergonomics: `use(promiseOrContext)` works conditionally in render; `ref` passes as a plain prop (`forwardRef` deprecated); render `<ThemeContext value={v}>` directly (`<Context.Provider>` deprecated).
- React Compiler 1.0: auto-memoizes renders and handlers; omit manual `useMemo`/`useCallback` unless DevTools Profiler proves a missed hot path (`items.toSorted(byName)` directly).

## 3-4. Tailwind v4 (`@theme`) and shadcn/ui v4

Tailwind v4 replaces `tailwind.config.js` with CSS-first `@import 'tailwindcss'; @theme { --color-bg-default: oklch(0.99 0 0); --color-accent: oklch(0.62 0.18 256); --spacing-4: 0.25rem; ... }` (never mix v3 JS config with v4 `@theme` or use stock `bg-blue-500`/`text-gray-700`; defend any font family against `references/anti-slop.md`).

Install `shadcn@latest` (`init`, `add button dialog`) as editable project source: immediately rebind colors, tiered radii, and shadows to your `@theme` tokens instead of shipping stock `bg-primary rounded-md` silhouettes.

## 5. Compound composition

Replace boolean-prop sprawl (`isThread`, `withMentions`) and `renderX` props with compound JSX slots sharing a `{ state, actions, meta }` context read via `use(ComposerContext)`: `<ComposerProvider><Composer.Frame><Composer.Input /><Composer.Submit /></Composer.Frame></ComposerProvider>`.

## 6. `<ViewTransition>` and `addTransitionType()` (React 19.3 stable)

Animates DOM Transitions only (`startTransition`, `<Suspense>`, `useDeferredValue`; plain `setState` does not animate). Wrap the changing element directly (`<ViewTransition><Card /></ViewTransition>`, never as an empty sibling `<ViewTransition />`). Omit `name` for enter/exit; set identical `name="card-hero"` on source and target only for cross-route shared-element morphs.

Branch CSS via `addTransitionType('navigate' | 'reorder' | 'reveal')` + `:active-view-transition-type(navigate)::view-transition-old(root)` (keeping a `default` fallback map). Priority budget: (1) shared element -> (2) Suspense reveal -> (3) list identity -> (4) state toggle -> (5) route enter/exit. Browser floors: same-doc Newly 2025-10-14 (Chromium 111+, Safari 18.0+, Firefox 144+); `:active-view-transition-type()` (125+ / 18.2+ / 147+); cross-doc Newly 2026-12-08 (126+ / 18.2+ / 162+).

## 7-9. Hydration, state management, and bans

- Hydration & SSR safety: set `document.documentElement.dataset.theme = localStorage.getItem('theme') || 'system'` in a synchronous `<head><script>` before hydration to prevent theme flash; keep RSC serialization payloads narrow; never store request/user data in module-level `let` variables (use `AsyncLocalStorage` or per-request factories).
- State picks: `TanStack Query` for server cache + Server Actions for writes; `Zustand` (selector-scoped) for cross-component client state; `Jotai` for fine-grained atoms. Avoid Redux boilerplate and high-frequency React Context updates.
- Hard bans: `'use client'` at root, `useEffect` data fetching in RSC apps, defensive `useMemo`/`useCallback` under React Compiler, synchronous layout reads (`getBoundingClientRect`/`offsetHeight`) during render (move to `useLayoutEffect`/rAF), raw hex/RGB, stock Tailwind ramps, v3+v4 config bridges, and `transition: all`.

Refs: `react.dev`, `tailwindcss.com`, `ui.shadcn.com/docs/changelog`.
