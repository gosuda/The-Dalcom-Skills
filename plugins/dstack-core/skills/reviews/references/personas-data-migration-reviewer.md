# Data migration lens

Run only when the diff touches schemas, migrations, or persisted data transforms. Data at rest is a mandatory defensive boundary. Cite `path:line`; follow `personas-_contract.md`.

Hunt:
1. Schema dump drift unexplained by a migration in the diff.
2. Inverted `CASE`/`IF`/enum mappings or lossy type narrowing (`text`->`varchar(n)`, `float`->`int`).
3. Irreversible drops/deletes without backup/rollback, or non-nullable columns added without backfill/default on live tables (P0/P1).
4. Deploy-window skew between live readers/writers and persisted rows, or orphaned references in jobs/serializers.
5. Risky data transforms lacking independent pre/post reconciliation predicates (counts, checksums, constraints; saved dumps are not proof) (P2).
