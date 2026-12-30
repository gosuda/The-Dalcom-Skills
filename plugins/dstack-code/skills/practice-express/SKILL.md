---
name: practice-express
description: 'Use when writing, reviewing, or refactoring Express code on Node.js. Not for Hono, NestJS, or plain Node scripts.'
---

# Express practice

Grounded against Express `5.3.0` (2026-12-12). Read `package.json` `express` pin and route layout first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for language tooling.

## Picks for new code

- In-process `supertest(app)`; `http-errors`; `helmet` (or `app.disable('x-powered-by')`); `cors` with explicit origin allowlist; `express-rate-limit` (`standardHeaders: 'draft-8'`); `pino-http` over `morgan`; `express-session` backed by an external store (never prod memory store or client-exposed `cookie-session`).

## Express 4 -> 5 changes & invariants

| Stale / wrong | Current | Since |
|---|---|---|
| `app.del`; `app.param(fn)`; `req.param(k)`; singular `req.acceptsCharset/Encoding/Language` | `app.delete`; `app.param(name, fn)`; `req.params`/`req.body`/`req.query`; plural `req.acceptsCharsets/Encodings/Languages` | 5.0.0 |
| `res.json(o, code)` / `res.send(b, code)` / `res.send(200)`; `res.redirect(url, code)` / `redirect('back')` / unallowlisted `redirect(input)`; `res.sendfile` | `res.status(code).json(o)` / `.send(b)` (`status` takes integers `100..999`); `res.sendStatus(200)`; `res.redirect(code, allowlistedUrl)` & `req.get('Referrer') \|\| '/'`; `res.sendFile` | Always / 5.0.0 |
| `express.static.mime` / dotfile serving; argless `res.vary()`; `clearCookie` `maxAge`/`expires`; thrown `app.listen` errors; `DEBUG=express:router` | `mime-types` package (dotfiles ignored by default); `res.vary(field)` (argless throws); `clearCookie` ignores expiry options; handle `app.listen(port, (err) => ...)`; `DEBUG=router,router:*` | 5.0.0 |
| Default `urlencoded({ extended: true })`; mutating `req.query`; assuming unparsed `req.body` is `{}` or `req.params` has `Object.prototype`; bare `*`/`?` or inline regex paths | `urlencoded` defaults `extended: false`; read-only simple `req.query`; `req.body` is `undefined` without parser; null-prototype `req.params`; named `/*splat` / `/{*splat}` & `/:file{.:ext}` + string-array routes (escape literal `()[]?+!`, quote `:"user-name"`) | 5.0.0 |
| `.catch(next)` wrappers on `async` routes; floating promises / unforwarded callback `err`; `<4`-arg error middleware or writing after `res.headersSent`; ignoring client abort; `trust proxy: true` | Express 5 forwards `async` rejections automatically (still return/catch inner promises and pass callback errors to `next(err)`); trailing `(err, req, res, next)` checking `if (res.headersSent) return next(err)`; abort upstream work on `req.signal` (Node `>=24.24.0` or `>=26.15.1` to clear high/critical CVEs); narrow `trust proxy` to `'loopback'`/explicit subnets | Always / 5.0.0 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run project `check` and `test` scripts under `timeout` (e.g. `timeout 300 pnpm test`), covering every changed route via in-process `supertest(app)`.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
