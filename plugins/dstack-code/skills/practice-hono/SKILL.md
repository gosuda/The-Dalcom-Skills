---
name: practice-hono
description: 'Use when writing, reviewing, or refactoring Hono web applications, routes, middleware, validation, streaming, RPC clients, or tests. Not for general TypeScript type design outside Hono or frontend component frameworks.'
---

# Hono practice

Grounded against `hono` `5.0.5` (2026-12-22; require `>= 5.0.5` or `>= 4.13.28` because older versions leak running streaming `GET` handlers after `HEAD` requests, `GHSA-mw99-gmf7-9h45` high—report vulnerable pins and raise only when asked). Read `package.json`, lockfile, runtime config (`wrangler.jsonc`, `cloudflare.config.ts`, `vite.config.ts`), and `AGENTS.md` first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for language tooling; export chained routes + `export type AppType = typeof app` from `src/app.ts` and bind runtime adapters in `src/index.ts`.

## Picks for new code

- `sValidator()` (`@hono/standard-validator`, `flattenErrors`) over `@hono/{zod,valibot}-validator`; typed `c.json(body, status)` for expected errors + `HTTPException`/`app.onError()` (`ApplyGlobalResponse` in `hono/client`); in-process `app.request()` / `testClient(app)` (`hono/testing`) and `@hono/cli` (`hono routes`, `hono request`, `hono batch`); default `SmartRouter` (`hono/quick` one-shot only; `hono/tiny` `<15KB` budgets only).

## Hono 4 -> 5 changes & RPC/security invariants

| Area | Stale / wrong | Current |
|---|---|---|
| Adapters, imports & v5 APIs | `hono/{bun,cloudflare-workers,deno,aws-lambda,vercel,netlify,service-worker,cloudflare-pages}`; legacy CJS; `app.mount`/`app.fire`; `c.req.{routePath,matchedRoutes}`; `createMiddleware`; `@hono/node-ws`; v4 `c.jsonT`/`c.stream`/`c.req.cookie`/`app.showRoutes` | `@hono/<runtime>` packages (`env`/`getRuntimeKey` in `hono/adapter`; Pages -> Workers static assets; single `npm:` or `jsr:` registry on Deno) + ESM; `mount()` (`hono/mount`), `fire(app)` (`@hono/service-worker`), `routePath(c)`/`matchedRoutes(c)` (`hono/route`), `defineMiddleware()` (`hono/handler`; skip experimental `defineHandler`), `@hono/node-server` `serve({ fetch, websocket })` (returns closable `http` server), `hono/{streaming,cookie,dev}` |
| Validation & typing | Assuming `c.req.json()` is `any` or re-reads body, or `c.req.query()` values are `string`; `c.json(undefined)`; mixed-case header keys; missing `Content-Type` in validator tests; `interface Bindings` | `c.req.json()` caches `Promise<unknown>` (`cloneRawRequest()` drops `Content-Length` on text edit); `query()` entries are `string \| undefined`; `c.body(null, 204)`; lowercase header names (`'idempotency-key'`) + `Content-Type: application/json`; `type Bindings = { ... }` |
| Routing & `hc` RPC | Unchained routes, adding child routes after `parent.route()`, `app.route('/books/*', b)`, `app.head()`, anchored/suffixed regex `/:id{^[0-9]+$}.json` or `/files/*/:n?`; `c.notFound()`, `.then()` chains, `c.status(201)`+object, relative `hc('/')`+`$url()`, unencoded `/` params, numeric `param`/`query` | Single chained `app` expression with children defined before `.route('/books', b)`; handle `HEAD` inside `app.get` (`c.req.method === 'HEAD'`); `/:id{[0-9]+}` (no `^`/`$`/suffix/post-wildcard optional); explicit `c.json(..., 404)`/`c.json(val, 201)` in `async` handlers; absolute URL or `$path()`, string args, `encodeURIComponent`, matched client/server `hono` pin + `hcWithType` |
| Errors, streams, auth & cookies | `try { await next() } catch`; assuming parent `onError` overrides sub-app or `HTTPException.getResponse()` keeps context headers; module-scope Workers `c.env`; relative/unguarded `serveStatic`; wildcard `cors({ credentials: true })`; overwriting `secureHeaders()`; unanchored `csrf` regex; `jwt()` missing `alg`/`iss`/`aud`; Bun `bodyLimit` >128MiB alone; `timeout()` on streams; v4 signed cookies / `!getSignedCookie()`; shared server JSX signals / unnarrowed JSX attrs; old `timingSafeEqual(buf)`/`bearerAuth`/`toSSG`/`getColorEnabledAsync` | Handle errors in `app.onError` (non-`Error` wrapped with `err.cause`; copy context headers onto `HTTPException` response); per-request `c.env`; `import.meta.url`-anchored `serveStatic` with protected files outside static roots (case-insensitive FS bypass!); explicit `cors` origin (`server.cors: false` in Vite); `secureHeaders({ overwrite: false })` before `poweredBy()`; `$`-anchored `csrf`; `jwt({ alg, verification: { iss, aud } })`; assert `basicAuth` env vars; set `Bun.serve` `maxRequestBodySize`; stream 3rd error arg + `stream.onAbort` timer + `'Content-Encoding': 'Identity'`; re-issue v5 cookies, distinguish `false` (bad sig) vs `undefined` (absent), honor `__Secure-`/`__Host-`/`<=400d`; narrow JSX `SignalLike<T>`; string `timingSafeEqual`, `bearerAuth({ invalidToken: { message } })`, `toSSG` `plugins: [..., defaultPlugin()]`, `getColorEnabled(c.env)` |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-typescript` gates plus portless CLI smoke checks (asserting `"ok": true` in JSON output):

```sh
timeout 30 pnpm exec hono routes src/app.ts && timeout 30 pnpm exec hono request /books src/app.ts
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
