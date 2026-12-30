---
name: practice-typescript
description: 'Use when writing, reviewing, or refactoring TypeScript, JavaScript, or Node.js code, tightening strict flags and narrow types, checking JSDoc, or repairing tsc errors and broken inference. Not for frontend framework component files, which the framework skill owns.'
---

# TypeScript practice

Grounded against TypeScript `7.1.2` and Node.js `26.15.1` LTS (2026-12-22; require Node `>= 26.15.1` for critical `JSON.parse()` memory-corruption `CVE-2026-143945`, or `>= 24.24.0` / `>= 22.24.0` for Dec 2026 `http2`/`tls`/`crypto`/`fs`/`net`/`permission` CVEs; set `engines.node` to `">=26.15.1 <27"` on new Node 26 projects). Read `package.json`, lockfile, `tsconfig.json`/`jsconfig.json`, `biome.json`, `.oxlintrc.json`/`oxlint.config.ts`, and `vitest.config.ts` first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- Exact-pinned `biome` (`-E`) + `oxlint --type-aware` (`oxlint-tsgolint`; keep ESLint alongside for `eslint-plugin-react-hooks` in React); `vitest` (`expect-type`) or built-in `node:test` (`--test-forbid-only` in Node `26.14+`) + `fast-check`; `pnpm` (pnpm 12 puts `packages`, `minimumReleaseAge`, `allowBuilds`, and catalogs in `pnpm-workspace.yaml`, keeping auth/registry/TLS in `.npmrc`); `effect` (typed errors) + `valibot` (Standard Schema boundary parsing; JSDoc `{ ok }` results + `{ cause }` faults in `checkJs`); built-in `Temporal`; `rolldown` `1.5.1` when bundling is needed.

## TypeScript 6/7, ES2026 & Node.js 26 changes

| Area | Stale / removed | Current |
|---|---|---|
| `tsconfig.json` (TS 6 & 7) | Implicit `rootDir` / `@types` auto-discovery; `"target": "es5"`, `downlevelIteration`, `node10`/`classic` resolution, `amd`/`umd`/`systemjs`/`none` module, `baseUrl`, `esModuleInterop: false`, `alwaysStrict: false`, `outFile`, `stableTypeOrdering`, `ignoreDeprecations: "6.0"`, `tsc foo.ts` beside `tsconfig.json` (`TS5112`), `"dom.iterable"` | Explicit `"strict": true`, `"rootDir": "./src"`, `"types": ["node"]`, `"module": "nodenext"` (or `"bundler"`/`"esnext"`), `"target": "es2026"` (`"esnext"` for `Temporal`/`using`), `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `"moduleDetection": "force"`, `verbatimModuleSyntax` + `isolatedModules`, `noImplicitReturns`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`, `paths` with `./src/...` or `package.json` `"imports": { "#/*": "./dist/*" }`, `"lib": ["dom"]`, bare `tsc` (note: keep Vue/Svelte/Astro/Angular template checkers on TS 6 / `typescript@npm:@typescript/typescript6` unless TS 7.1 support is verified) |
| Syntax & JSDoc | `module Foo {}`; `asserts { type: "json" }`; eager `import * as ns`; UTF-16 template-literal splitting assumption; JSDoc value-as-type, `@enum`, closure fn types, postfix `!`, `prototype`/`this`-alias hacks | `namespace Foo {}`; `with { type: "json" }`; `import defer * as ns` (`esnext`/`preserve`); code-point template-literal splits (7.0); JSDoc `typeof val`, `@typedef` union, arrow types, plain `T`, standard classes |
| ES2026 & Node 26 | `err instanceof Error`; GC/`AbortSignal` cleanup (`DEP0200`/`DEP0209`); `new Date()`; manual `Map` `has`+`set`; `[...a, ...b]` iterables; `Buffer.from(s, 'base64')`; float `reduce(+)`; async-iterable loops; `Duplex.toWeb` `{ type }` (`DEP0201`); `module.register()` (`DEP0205`); `node:sqlite` `*Sync` (`DEP0210/211`); double `Hmac.digest()` (`DEP0206`); `--experimental-transform-types`; extensionless ESM imports | `Error.isError(err)`; `using` / `await using`; `Temporal`; `map.getOrInsert` / `getOrInsertComputed`; `Iterator.concat`; `Uint8Array.fromBase64`/`toBase64`/`fromHex`/`toHex`; `Math.sumPrecise`; `await Array.fromAsync`; `{ readableType: 'bytes' }`; `module.registerHooks()`; `node:sqlite` `Database`/`Statement`; single-use `Hmac`; native erasable TS stripping (`--no-strip-types` disables) + mandatory file extensions |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`tsc --noEmit` remains mandatory alongside `oxlint` since oxlint skips ignored files; use `-p jsconfig.json` on JS projects):

```bash
timeout 60 pnpm exec biome check <changed-files> && timeout 300 pnpm exec oxlint --type-aware
timeout 300 pnpm exec tsc --noEmit && timeout 600 pnpm exec vitest run
```

## References

Load `references/{type-repair,practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
