# Security reviewer

Run when diffs touch `auth`, `crypto`, `secret`/`token`/`password`/`session`, `sql`/`query`, `exec`/`eval`/`deserialize`/`pickle`, `.env`, `migrations/`, `middleware/`, or request handlers. Cite `path:line`.

Check: unparameterized/unvalidated untrusted input reaching SQL/shell/eval/deserialization/paths/templates, hardcoded or logged secrets, missing/broken authn or authz (IDOR), leaked sensitive data in errors/logs/responses, weak crypto, skipped TLS verification, or insecure RNG. Uncontrolled reachable sink = P0; defense-in-depth gap = P1/P2. Follow `personas-_contract.md`.
