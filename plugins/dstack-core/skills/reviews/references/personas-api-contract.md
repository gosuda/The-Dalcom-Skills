# API contract reviewer

Run only when exported or public surfaces change. Use `ast-grep` for signatures and `git grep` for call sites; cite `path:line`.

Check:
1. Unmigrated exported signature, return-type, or error-type changes.
2. Narrowed inputs or widened outputs breaking existing callers, or missing boundary validation letting invalid external data cross into trusted types.
3. Wire or on-disk default, enum, or serialization changes.
4. Silent semantic changes under unchanged signatures.
5. Breaking public changes missing version bump or deprecation notice (shipped break = P0/P1; repo-internal migrated surface = P2).

Follow `personas-_contract.md`.
