---
name: practice-sql
description: 'Use when writing, reviewing, or migrating SQL, schema, or migration files for any engine, including PostgreSQL, MySQL, MariaDB, SQLite, and SQL Server. Not for ORM models and query builders inside an application.'
---

# SQL practice

Grounded against Atlas CLI `1.4.0` (2026-12-12) and `sqlfluff` `4.6.1` (2026-12-22; first release where `--library-path none` overrides `.sqlfluff` `library_path`). Identify engine + version first from migration config (`atlas.hcl`, `migrations/`, `flyway.conf`), app driver/connection string, `compose.yaml`/`Dockerfile` tag, and `Makefile`/`Justfile`; query live version only on a user-named server. Respect project pins—never raise pins unasked, emit newer syntax without noting version requirements, or write to unnamed servers. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Safeguards (blocking checks)

1. Bind every value as a parameter; quote or allowlist dynamic identifiers (diff must contain zero `+`/`%`/`format`/f-string SQL interpolation).
2. Run identical predicate `SELECT count(*)` before `UPDATE`/`DELETE` and match expected count; require explicit request intent for `WHERE`-less mutations.
3. Wrap data changes in an explicit transaction; compare driver affected-row count before `COMMIT`, else `ROLLBACK`.
4. Require explicit approval of exact statement text, named environment, and verified existing restore snapshot/backup before `DROP`, `TRUNCATE`, or column/table removal (and before any production destructive/DDL run).
5. Print and verify connected target before executing: `SELECT current_database()` (PostgreSQL), `SELECT DATABASE()` (MySQL/MariaDB), `SELECT DB_NAME()` (SQL Server), or `PRAGMA database_list` file path (SQLite `main` is always named `main`).
6. Prepend engine lock-wait + statement timeouts (or client-side bound when server lacks statement timeout) and use engine-specific online DDL forms.
7. Migrate via separate expand -> batched backfill (commit per batch, never inside DDL tx) -> contract steps; verify reverse migration on a restored copy or document irreversibility + reason.
8. Enforce least-privilege roles: read-only role for analysis (`read-only` open mode on SQLite); dedicated migration role verified via privilege queries (`references/postgresql.md`, `SHOW GRANTS FOR ... [USING]`, `sys.database_permissions` + `sys.database_role_members`).
9. Bound interactive reads with row limits or keyset predicates and inspect `EXPLAIN` plans before heavy live queries; state required isolation level on check-then-write paths.
10. Never print/log credentials or PII rows (counts and keys only). Drain all `RETURNING`/`OUTPUT` rows into memory before `COMMIT` (SQLite blocks `COMMIT` on unread `RETURNING` rows; SQL Server emits `OUTPUT` rows even on rollback) and trigger side effects only after commit returns.

## Picks for new code

- Formatter/linter: `sqlfluff --dialect <postgres|mysql|mariadb|sqlite|tsql>` (28 documented dialects, exit codes `0`/`1`/`2`) over `sqruff`.
- Migration planner/linter: Atlas CLI (`atlas migrate lint`, `atlas schema diff`; built-in destructive/lock/rewrite/scan analyzers; custom rules/`force`/review policy require Atlas Pro) over manual eye review.
- Backfill data diff: `reladiff` (MIT; v0.6.0, verify recent commits before large runs) over archived `datafold/data-diff`.

## Cross-engine changes

| Area | Stale | Current | Since |
|---|---|---|---|
| JSON & SQLite JSON | `text` parsed per read; opt-in JSON1 | SQL:2023 `JSON` (T801); SQLite `text`/`jsonb` blob (`3.45.0`) + built-in JSON functions (`3.38.0`) | SQL:2023 / SQLite 3.38..3.45 |
| Generated columns | Copy triggers | `GENERATED ALWAYS AS (expr)` (SQLite defaults `VIRTUAL`; `ALTER TABLE ADD COLUMN` allows `VIRTUAL` only) | SQLite 3.31 / MySQL 8.4 |
| Returning rows | Post-write `SELECT`; assuming input order or post-trigger values | `RETURNING` (`OUTPUT` on SQL Server; no `RETURNING`); unordered unless re-queried; SQLite returns pre-`AFTER`-trigger values | SQLite 3.35 / MariaDB / SQL Server |
| `MERGE` & window frames | Assuming `MERGE` or `GROUPS` everywhere; multi-match `MERGE UPDATE` | No `MERGE` in MySQL 8.4 / SQLite; dedupe SQL Server `MERGE UPDATE` sources; SQLite supports `ROWS`/`RANGE`/`GROUPS` + `EXCLUDE` while MySQL 8.4 supports `ROWS`/`RANGE` only | SQLite 3.28 / MySQL 8.4 / SQL Server |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (pass `--library-path none` on `sqlfluff >= 4.6.1` so `.sqlfluff` cannot execute arbitrary Python):

```sh
timeout 120 sqlfluff lint --library-path none --dialect <label> <path>
timeout 120 sqlfluff parse --library-path none --dialect <label> <file.sql>
timeout 300 atlas migrate lint --dir file://<migrations-dir> --dev-url <scratch-url>
```

`<scratch-url>` must be an empty scratch DB (`sqlite://dev?mode=memory`, `docker://postgres/17/dev`, `docker://mysql/8/dev`, `docker://sqlserver/2022-latest/dev`), never a live DB.

## References

Load engine guide `references/{postgresql,mysql-mariadb,sqlite,sql-server}.md` plus task chapters `references/{safeguard-and-lint-tools,practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md`.
