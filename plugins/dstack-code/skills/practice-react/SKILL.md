---
name: practice-react
description: 'Use when writing, reviewing, or refactoring React 19 components, hooks, effects, Actions, transitions, or refs, or when upgrading code that still uses forwardRef, Context.Provider, ReactDOM.render, or manual memoization. Not for Next.js routing, caching, or server functions, which practice-nextjs owns.'
---

# React practice

Grounded against React `19.3.1` and React Compiler `1.0.0` (2026-12-22). Read `package.json`, lockfile, and Vite/framework config first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for language tooling.

## Picks for new code

- Vite `8` + `@vitejs/plugin-react` `6` (CRA deprecated); React Compiler `1.0` (`babel({ presets: [reactCompilerPreset()] })` via `@rolldown/plugin-babel` in plugin-react 6; skips unanalyzable components individually) over manual `useMemo`/`useCallback`/`memo` (keep existing manual memo unless tested); ESLint `10` + `eslint-plugin-react-hooks` `7.1` over `oxlint` (`oxlint` `1.98.0` still lacks `config`/`gating` rules and puts `rules-of-hooks` under off-by-default Pedantic); React Router `8` framework mode (ESM, Node `>=22.22`, React `>=19.2.7`, Vite `7`/`8`); `@tanstack/react-query` `5`; `react-error-boundary` `6` outside Next.js.

## React 19 -> 19.3 changes

| Stale | Current | Since |
|---|---|---|
| `forwardRef`; `<Ctx.Provider value>`; string refs; `el.ref`; non-cleanup ref callback return; `findDOMNode`; `propTypes`/`defaultProps` | `{ ref, ...props }` prop; `<Ctx value>`; callback/object ref (`<Fragment ref={ref}>` in 19.3 exposes `focus`/`blur`/`addEventListener`/`observeUsing`/`scrollIntoView`); `el.props.ref`; return cleanup fn or void; typed props + default params | 19.0 / 19.3 |
| `useContext` blocked by early return; `useRef()` / `MutableRefObject<T>`; explicit generic `useReducer<...>`; global `JSX` namespace | `use(Ctx)` after early returns; `useRef(null)` & `RefObject<T>`; param-typed `useReducer(reducer)`; `declare module 'react' { namespace JSX { ... } }` | 19.0 |
| Suppressed effect deps; `isVisible && <Page />` losing state; `typeof window !== 'undefined'`/`mounted` state; sync `setState` in effect | `useEffectEvent` (never in dep array, 19.2); `<Activity mode={isVisible ? 'visible' : 'hidden'}>` (19.2); `use(browser())` from `react-dom` (19.3); derive in render or update in event handler (`set-state-in-effect`) | 19.2 / 19.3 |
| Manual form pending/error state or `react-dom` `useFormState`; `<ViewTransition>` outside transition; render-created promise in `use()`; sibling-blocked Suspense | `<form action>`, `useActionState` (`react`), `useOptimistic`; `startTransition` + `addTransitionType('next')`; cached/Suspense-library promises; immediate Suspense fallback commit + sibling pre-warming | 19.0+ |
| `ReactDOM.{render,hydrate,unmountComponentAtNode}` / UMD builds; `react-test-renderer` / `react-dom/test-utils` `act` / `fireEvent` / bare `jest-dom` / `node` env | `createRoot`/`hydrateRoot`/`root.unmount()` + ESM; `@testing-library/react`, `act` from `react`, awaited `userEvent.setup()`, `@testing-library/jest-dom/vitest` (jest-dom 8 + Vitest 5) with `test.environment: 'jsdom'` | 19.0+ |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-typescript` typecheck/unit tests plus:

```sh
timeout 120 pnpm exec eslint . && timeout 300 pnpm exec vite build
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
