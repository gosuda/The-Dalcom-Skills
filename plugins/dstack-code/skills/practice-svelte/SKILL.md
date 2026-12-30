---
name: practice-svelte
description: 'Use when writing, reviewing, or refactoring Svelte 5 or SvelteKit 3 code, including runes, load functions, form actions, adapters, and Vite config. Not for React or Vue components.'
---

# Svelte practice

Grounded against `svelte` `5.63.0` and `@sveltejs/kit` `3.6.0` (2026-12-22). Read `package.json`, `vite.config.js` (`sveltekit(...)`), `tsconfig.json` (`extends: "$app/tsconfig"`), `src/env.ts`, `src/params.ts`, `hooks.server.ts`, `src/app.d.ts`, `eslint.config.js`, and `.prettierrc` first—never raise pins or run `npx sv migrate` unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for non-`.svelte` tooling.

## `.svelte` toolchain overrides and floors

- Overrides over `practice-typescript`: Prettier `3` + `prettier-plugin-svelte` `4` and ESLint `10` + `eslint-plugin-svelte` `3` (`extraFileExtensions: ['.svelte']`, `projectService: true`) over `biome`/`oxlint`; `svelte-check` `4.8` (`sv check`) over `tsc --noEmit`; pin `typescript` `6.0.3` (avoid `7.1+`/`--tsgo` unless already used: `svelte-check` `4.8` TS 7 mode needs `@sveltejs/ts-content-mapper` and omits implicit `./$types` route typing); use `error`/`fail` + `App.Error` (`src/app.d.ts`) over throwing inside `load`.
- Floors: `@sveltejs/kit` `3.6.0` needs Node `>= 22.17`, TS `6` or `7.1+` (not `7.0`), Vite `>= 8.0.12`, Svelte `>= 5.57.1`, `@sveltejs/vite-plugin-svelte` `7`. `@sveltejs/package` `4.0.1` needs Node `^24.22.0 || >= 26.9.0`, bundles TS `7.1`, outputs `dist/src` + `dist/types` (`svelte` export condition), and drops preprocessors/`files.lib`/`alias`.

## Svelte 5 & SvelteKit 3 changes

| Stale | Current | Since |
|---|---|---|
| Implicit `let` / `export let`; `$: x = ...`; `$:` blocks; `$state(bigList)` reassign-only | `$state(0)` (`$state.snapshot` for external/clone, `$state.eager` for instant UI, `$state` class fields + `createSubscriber` over stores); `let { v = 0 } = $props()` (`$bindable()` sparingly; `PageProps`/`LayoutProps` from `./$types`); `$derived` / `$derived.by`; `$effect` for external DOM sync only (never `if (browser)`); `$state.raw` | Svelte 5.0 |
| `<slot>`/`$$slots`/`<svelte:fragment>`; `on:click`; `<svelte:component>` / `<svelte:self>` | `{#snippet r(x)}` + `{@render r(x)}` + `children` (`Snippet<[T]>`, exportable from `<script module>`); `onclick`; `<C />` / explicit self-import | Svelte 5.0 |
| `class:active={on}`; `use:action`; string `setContext`; `{@const}` / `{@debug}`; invalid transition modifiers; experimental `async`/`remoteFunctions` | `class={{ active: on }}` / `class={[...]}` (`5.16`, dir deprecated `5.62`); `{@attach}` (`svelte/attachments`, `5.29`); `createContext<T>()` -> `[get, set, has]` (`5.40`/`5.57`); `{const x = ...}` (`5.56`); `$inspect` / `$inspect.trace()` (`5.60`); valid modifiers only (`5.60`); keep `experimental.async` & `remoteFunctions` off (if enabled, use `<svelte:boundary>` + `$effect.pending()`, no `await` in bindings/transitions/animations/attachments) | Svelte 5.16..5.62 |
| `svelte.config.js` `kit` options; `$lib` alias; `$app/stores` (`$page`), `base`/`assets`/`resolveRoute` | `sveltekit({ adapter, csrf, paths, tracing })` in `vite.config.js` (Vercel `edge` removed); `package.json` `imports` `#lib/foo.js`; `$app/state` `page.url.pathname` during render only (never in `load`), `asset('logo.svg')` (no leading `/`), `resolve('/blog/[slug]', { slug })` | SvelteKit 3.0 |
| `$env/*`; `error(404, { message })`; `invalidateAll`/`pushState`/`replaceState`; `+server.js` `json()`/`text()`; `src/params/` files & `src/lib/server`-only rule | `src/env.ts` `defineEnvVars` (`@sveltejs/kit/env`) -> `$app/env/{private,public}`; `error(404, 'Not found', { code })` (`handleError` sees all errors); `refreshAll()` & `goto(path, { shallow: true, state })`; `Response.json(data)`; `src/params.ts` `defineParams`, and any `server` dir/segment outside `src/routes` & `static` is server-only | SvelteKit 3.0 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Prefer project scripts + unit tests, else:

```sh
timeout 120 pnpm exec prettier --check . && timeout 120 pnpm exec eslint .
timeout 180 pnpm exec svelte-check --tsconfig ./tsconfig.json
```

Add `--fail-on-warnings` or `--diagnostic-sources js,svelte,css --output machine` for strict CI checks.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
