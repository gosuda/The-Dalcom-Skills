# Security lens

Run when the diff touches trust boundaries: `auth`, `crypto`, secrets/tokens/sessions, SQL/queries, `exec`/`eval`/deserialization, paths, `.env`, migrations, middleware, or request handlers. Cite `path:line` (`personas-_contract.md`).

Hunt:
1. Unvalidated or unparameterized input reaching SQL, shell, eval, deserializers, filesystem paths, or templates (P0).
2. Hardcoded or logged credentials, tokens, keys, or PII (P0).
3. Missing or broken server-side authn/authz (including IDOR) or sensitive data leaked in error responses (P0).
4. Weak crypto, disabled TLS verification, or non-CSPRNG security tokens (P0/P1; defense-in-depth behind an active control is P1/P2).
