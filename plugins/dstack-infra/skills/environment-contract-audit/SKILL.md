---
name: environment-contract-audit
description: 'Use when environment-dependent code, templates, or deployment configuration changes, or when runtime configuration is missing. Produces a bidirectionally reconciled environment-variable contract.'
---

# Environment contract audit

Reconcile environment variables bidirectionally across declared code/template/config consumption surfaces and `.env`/CI/manifest supply sources, verifying `required vs optional` and `public vs secret` scope alignment. Strictly read-only unless explicit current-turn human confirmation authorizes editing a local/remote config or secret (never infer consent, and halt immediately as `unsafe-exposure` before placing any secret into a public scope).

## Bidirectional audit procedure

1. Require both declared consumption surfaces (code, templates, runtime/deploy configs) and supply sources (`.env*`, CI secrets, deploy manifests); stay inside those surfaces and halt `blocked` if supply or consumption cannot be determined.
2. Inventory every referenced env var with `(required|optional, public|secret)` annotations.
3. Diff supply vs consumption to flag: (a) consumed but unsupplied, (b) supplied but unconsumed, and (c) public/secret or required/optional scope mismatches.
4. Assign a concrete fix per mismatch (add supply, delete dead reference, fix scope, or document override) and emit the contract table (`name | required/optional | public/secret | supply source | consumption sites | status`) closing with `reconciled`, `partial`, `blocked`, or `unsafe-exposure`.
