---
name: practice-nestjs
description: 'Use when writing, reviewing, or refactoring NestJS backends built from modules, controllers, and providers. Not for frontend work or other server frameworks.'
---

# NestJS practice

Grounded against NestJS `12.6.3` (2026-12-12) and `12.7.0`..`12.7.4` (2026-12-22; require `>= 12.7.4` on 12.7 because `12.7.0`..`12.7.3` add 25..30% CPU overhead on JSON routes). Read `package.json`, `nest-cli.json`, `tsconfig.json`, `.env`, and `ConfigModule` first—never raise `@nestjs/*` pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-typescript` for language tooling.

## Picks for new code

- `StandardSchemaValidationPipe` + Valibot (runtime + static types, also works in `ConfigModule` `validationSchema`; Joi requires `>= v18` under `validationOptions.libraryOptions`); `@nestjs/drizzle`; `@nestjs/authentication` (`PasswordHasher` scrypt) over `@nestjs/passport` + argon2; `ConsoleLogger` (`json: true`); `@nestjs/observe` (`openTelemetry` lifecycle spans + W3C trace store across HTTP/GraphQL/gRPC/queues); built-in `app.useSecurityHeaders()` + `app.enableCsrfProtection()` (12.1+, configured before `app.listen()` with cross-origin `trustedOrigins`); explicit `NodeAdapter` (`@nestjs/platform-node`, v13 default) or `FastifyAdapter`; Jest on Node `>= 24.24.0` or `>= 26.15.1` for CJS loading ESM v12 packages (older Node fails with `ERR_REQUIRE_ASYNC_MODULE` or carries high/critical CVEs); in-process e2e via `supertest(app.getHttpServer())` or `app.inject()`.

## NestJS 12 changes and invariants

| Avoid (stale / wrong) | Write instead | Since |
|---|---|---|
| Auth in pipes/interceptors; field injection; `REQUEST`-scoped providers/controllers; custom `AsyncLocalStorage` | Middleware -> Guards (authz) -> Interceptors (transform) -> Pipes (validate) -> Handler -> Filters (errors); constructor DI; `Scope.DEFAULT` singletons reading handler args or `ObserveModule`/`tracerService.getAttribute()` (`nestjs-cls`) | Always / 12 |
| Base-only `@Optional()`; uninstantiable `APP_GUARD`; per-handler validation | Redeclare `@Optional()` on subclasses (12); concrete providers (startup fails in 12.2); global `app.useGlobalPipes(new StandardSchemaValidationPipe())` | Always / 12.2 |
| `class-validator` traps: `import type`/interface DTO, `@IsOptional()` or `PartialType()` when `null` must fail, `Dto[]` body, default `error.target`, string `FileTypeValidator('font/woff')`, missing `fileType`, `>5` upload nesting | Concrete DTO class (or `@Body({ schema })`), `@ValidateIf((_, v) => v !== undefined)`, `PartialType(Dto, { skipNullProperties: false })`, `ParseArrayPipe({ items: Dto })`, `validationError: { target: true }` + `maxErrorMessagesLength` (12.2), `RegExp` prefix + mandatory `fileType` + route `limits.fieldNestingDepth` (12.7; arrays/primitives rejected for class DTOs) | Always / 12.2 / 12.7 |
| Plain objects behind `ClassSerializerInterceptor`; serializing `StreamableFile`; message-text client branching | Entity instances or `@SerializeOptions({ type, excludeExtraneousValues: true })`; `StandardSchemaSerializerInterceptor` applies per item/stream line (`StreamableFile` passes through); `new BadRequestException(msg, { errorCode })` | Always / 12 |
| Root-first `onModuleInit` assumption; implicit shutdown hooks; Terminus `HealthCheckError`; implicit route conflict order | Deepest-imported-first `onModuleInit`; explicit `app.enableShutdownHooks()`; `HealthIndicatorService.check(k)` `.up()`/`.down()`/`.attempt().withTimeout()`; opt-in `routeConflictPolicy` & `routeResolutionStrategy` | Always / 12 |
| Forced ESM rewrite; Lambda CJS `require(esm)` crash; Webpack CLI flags; legacy `nats` / `subscriptions-transport-ws`; multi-major jump | Stay CJS if desired (`NODE_OPTIONS=--experimental-require-module` on Lambda); `--builder rspack`; `@nats-io/transport-node` (NATS v3) & `graphql-ws`; upgrade one major at a time via `nest upgrade` | Always / 12 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run project `lint`, `test`, and `test:e2e` scripts under `timeout` (e.g. `timeout 600 pnpm run test:e2e`), covering every changed handler via `supertest` or `app.inject()`.

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
