---
name: practice-vue
description: 'Use when writing, reviewing, or refactoring Vue 3 single-file components, composables, and Nuxt applications built with TypeScript, Vue Router, and Pinia. Not for React or Svelte components, or for server-only Node services.'
---

# Vue practice

Grounded against `vue` `3.5.47` and `nuxt` `4.7.1` (2026-12-12; never pin `3.6.0-rc.*`, and keep TypeScript `5`/`6` or `@typescript/typescript6` because `vue-tsc` `3.4` needs `typescript/lib/tsc`, absent in TS `7`). Read `package.json`, lockfile, `nuxt.config.ts`, `vite.config.ts`, `tsconfig.json`, `eslint.config.{js,mjs}`, and `.prettierrc` first—never raise pins or run `pnpm nuxt upgrade` unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for non-`.vue` tooling.

## `.vue` toolchain overrides

- `vue-tsc` `3.4` (`--noEmit`, or `--declaration --emitDeclarationOnly`; Vite never typechecks); ESLint `10` flat config + `eslint-plugin-vue` `10` + `@vue/eslint-config-typescript` (`withVueTs`, or `@nuxt/eslint` `withNuxt`—no `.eslintrc`) + Prettier `3` over `oxlint`/`biome`; `@vue/test-utils` `2.6` (`happy-dom`) + `@nuxt/test-utils` `4.5` (`mountSuspended`, `mockNuxtImport`, split `runtime`/`e2e` via `defineVitestProject`); Pinia `4` setup stores over Vuex. Nuxt `4.7.1` requires Node `^22.22.3 || ^24.15.0 || >=26.0.0`.

## Vue 3.5 & Nuxt 4 changes

| Stale | Current | Since |
|---|---|---|
| Options API; runtime `defineProps`/`defineEmits`; `:value`+`@update:modelValue`; `withDefaults(...)` | `<script setup lang="ts">`, type-based `defineProps<T>()`/`defineEmits<T>()`, `defineModel<T>({ required: true })` (never reference destructured props in `defineModel` options, `3.5.44`), reactive prop destructuring `const { size = 'md' } = defineProps<Props>()` (pass `() => size` to composables + `toValue()`) | Vue 3.2..3.5 |
| `ref(null)` for template ref; manual watcher abort / `{ deep: true }` on huge trees / one-shot watch; counter DOM ids; `this.$refs` / untyped slots | `useTemplateRef('input')`; `onWatcherCleanup(...)`, `deep: <num>`, `{ once: true }` (3.4); `useId()`; `defineExpose(...)` before `await` & `defineSlots<...>()` (note: `watchEffect` tracks only pre-`await`, `v-for` refs are unordered, SSR touches DOM only in `onMounted`/`onUnmounted`) | Vue 3.2..3.5 |
| Root `pages/`/`components/`/`composables/`; `future.compatibilityVersion: 5`; `$fetch` in setup or keyless `useAsyncData(fn)` | `app/{pages,components,composables,app.vue,error.vue}` + `server/`; leave `compatibilityVersion` unset; `await useFetch` or `useAsyncData('user:' + id, fn)` (`$fetch` in event handlers only; `callOnce()` for Pinia init; omit `lazy` to block nav) | Nuxt 3.9..4.2 |
| Auto-imported `h3` `defineEventHandler`; `{ statusCode, statusMessage }`; `isError`; `event.node`/`event.path`; undecoded `getRouterParam`; bare `sendRedirect`; adding `nitro` dep | Explicit `import { defineHandler, createError, isNuxtError, getRequestURL, getRouterParam, sendRedirect } from 'nuxt/server'` (`createError({ status, statusText })`, `event.req`/`res`, `getRequestURL(event).pathname`, `getRouterParam(e, k, { decode: true })`, `return sendRedirect(...)`); keep `nitropack` v2 unless Nitro v3 RC is requested | Nuxt 4.6..4.7 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Prefer project scripts + unit tests, else:

```sh
timeout 120 pnpm exec prettier --check . && timeout 300 pnpm exec eslint . && timeout 300 pnpm exec vue-tsc --noEmit
# Plus on Nuxt projects:
timeout 600 pnpm exec nuxt build
```

## References

Load `references/{practices,common-failures,security,performance,testing,versions-and-sources}.md` as needed.
