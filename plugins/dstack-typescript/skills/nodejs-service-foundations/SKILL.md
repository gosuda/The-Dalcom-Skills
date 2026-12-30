---
name: nodejs-service-foundations
description: 'Use when asked to set up or harden Node.js service foundations (env validation, logging, typed errors, type stripping, shutdown wiring) or implement graceful SIGTERM/SIGINT connection draining and health-check signaling.'
---

# Node.js service foundations

Scaffold fail-fast Node.js service foundations (`src/env.ts`, `src/logger.ts`, `src/errors.ts`, strict `tsconfig.json`, `package.json`, and `AbortController` `SIGTERM`/`SIGINT` spine; or load `references/graceful-shutdown.md` when full `503` readiness flip, in-flight request draining, external handle teardown, and companion shutdown tests are requested). Local project files and declared package installs only (VCS rollback).

## Fail-fast boundary config, redaction, typed errors, and verification

Require project root, typed env-var spec (`required` vs `optional + default`), secret key names, `{code, message, httpStatus}` error catalogue, and explicit structured logger package (e.g., `pino`):
1. `src/env.ts`: parse and validate `process.env` at startup boundary (`string`, `number`, `boolean`, `URL`); throw descriptive error and `process.exit(1)` BEFORE server bind on any missing/malformed var, exporting a `Object.freeze`d config.
2. `src/logger.ts`: emit ISO-8601 JSON with request-id correlation and a redaction serializer replacing every declared secret key with `"[REDACTED]"` across all levels.
3. `src/errors.ts`: export `ServiceError` (`code`, `message`, `httpStatus`, `cause?`) plus subclasses/factories preserving `instanceof ServiceError` and exact `httpStatus` mapping.
4. `Shutdown`: wire `SIGTERM`/`SIGINT` -> `AbortController.abort()` -> drain -> exit `0` (non-zero on timeout), or full `references/graceful-shutdown.md`.
5. Prove all six checks before returning: valid-env JSON startup, missing-env pre-bind exit `1`, zero-error `tsc --noEmit` (zero `@ts-ignore`/`any`), `instanceof ServiceError` + `httpStatus`, `[REDACTED]` secret log output, and `503`/drain test when applicable.
