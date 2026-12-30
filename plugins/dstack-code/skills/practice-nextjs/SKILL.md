---
name: practice-nextjs
description: 'Use when writing, reviewing, or refactoring Next.js 16 App Router code: routes, caching, Server Actions, proxy.ts, config, error boundaries, images, or tests. Not for plain React components with no Next.js file or API, which practice-react owns, or for other frameworks.'
---

# Next.js practice

Grounded against Next.js `16.5.3` LTS (2026-12-22; require `>= 16.5.2` or `>= 15.5.31` due to high-severity advisories). Read `package.json`, lockfile, `next.config.ts`, `tsconfig.json`, ESLint, and test configs first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Defer language tooling to `practice-typescript` and React/ESLint rules to `practice-react`.

## Picks for new code

- ESLint (`eslint-config-next` directly; `next lint` removed in 16; peer range `<6.1.0` warns on TS 7); Playwright `1.66` over Cypress/Vitest for async Server Components & App Router navigation; Drizzle ORM `0.45` (`0.45.4` stable vs Prisma `8.0.0-rc.45`); `catchError` (`next/error`) over React class boundaries (lets `notFound()`/`redirect()` pass through and exposes `retry()`).

## Next.js 16 App Router changes

| Area | Stale | Current | Since |
|---|---|---|---|
| Request APIs & types | Sync `params`, `searchParams`, `cookies()`, `headers()`, `draftMode()`; hand-written page prop types; root-param prop drilling | `await props.params`, `await cookies()`, `await headers()`, `await draftMode()`; generated `PageProps<'/posts/[slug]'>` (`next typegen`); `import { lang } from 'next/root-params'` + `await lang()` in Server Components / `'use cache'` (not Route Handlers/Actions) | 15.5 / 16..16.3 |
| Caching | `experimental.{dynamicIO,ppr}` / implicit caching; bare `'use cache'`; unbounded async reads; implicit static check | `cacheComponents: true` + `partialPrefetching: true`; dynamic by default until `'use cache'` + `cacheLife()`/`cacheTag()` (`default`/`hours`/`max` etc.; `<5m` excluded from prerender); `<Suspense>` around async reads; pass session props into `'use cache'` or use `'use cache: private'` / `'use cache: remote'` (16.5); `export const ensureStatic = 'navigation'` & `await navigation()` (16.4) | 16..16.5 |
| Invalidation & proxy | Single-arg `revalidateTag('t')`; reload after action; `middleware.ts` + middleware-only auth | `revalidateTag('t', 'max')` (SWR), `updateTag('t')` (read-your-writes in Actions), `refresh()` (uncached refresh); `proxy.ts` (`export function proxy`, Node runtime, optimistic redirects across all routes) + mandatory `verifySession()` in every DAL function, Action, and Route Handler | 16 |
| Errors, bundler & config | Class boundary / `unstable_catchError` / `reset()`; `next dev --turbopack` / `experimental.turbopack`; leftover webpack config; `@import '~pkg/x.css'`; `serverRuntimeConfig`/`publicRuntimeConfig` / AMP; untested memo removal | `'use client'` `catchError(function Fallback(props, { retry }: ErrorInfo) { ... })` (16.3); top-level `turbopack` key (`next build --webpack` if legacy webpack stays); `@import 'pkg/x.css'`; env vars; `reactCompiler: true` + `babel-plugin-react-compiler` (keep existing `useMemo`/`useCallback` unless effect dependencies are retested) | 16..16.3 |
| Routes, images & tests | Parallel slot missing `default.js`; `images.domains` / `next/legacy/image` / unallowlisted `quality={90}` or query-string local `src`; Vitest on async RSC or hidden cached DOM | `default.js` in every parallel slot; `images.remotePatterns`, `next/image`, `images.qualities` (default `[75]`), `images.localPatterns`, 4h `minimumCacheTTL`, 3 max redirects, no `16` in `imageSizes`; Playwright with `getByRole` / `.filter({ visible: true })` (Cache Components keep prior pages hidden in DOM) | 16 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`next typegen` must precede `tsc`; lint via ESLint per `practice-react`):

```sh
timeout 300 pnpm exec next typegen && timeout 300 pnpm exec tsc --noEmit
timeout 300 pnpm exec vitest run && timeout 600 pnpm exec playwright test && timeout 600 pnpm build
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
