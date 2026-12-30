---
name: refactor-break-compat
description: 'Use when modernizing APIs, breaking and cutting over exported or internal contracts, removing compat shims, deprecation cycles, or feature flags, or rewriting a subsystem cleanly with zero dual paths. Not for behavior-preserving internal cleanup without contract changes: use simplify.'
---

# Breaking refactors

Tear out legacy API shapes, compatibility shims, deprecation aliases, feature flags, and version branches, and migrate every in-scope consumer to the new contract in one atomic VCS-recoverable cutover. Local tracked writes only, zero network mutations.

## Procedure

1. Bind the old surface, replacement contract, and behavioral proof command. If the old surface, replacement contract, or behavioral proof is missing—or if a known required behavior has no replacement—stop and report the missing item or unreproduced consumer behavior before deleting anything.
2. Build the blast-radius manifest across the tree with `ast-grep` and `rg`: every file, caller, dynamic/reflective/string reference, config key, env var, test, and doc link touching the old shape. Ask for explicit human approval only when the cutover breaks an out-of-scope consumer you cannot migrate or mutates persisted data/wire formats at rest; in-scope VCS-recoverable cutovers proceed directly without a confirmation pause.
3. Cut over atomically: delete old shims, adapters, legacy branches, and obsolete flags (never comment out; spare flags shared by live paths) and migrate every manifest caller to the new contract in the same unit. Converge directly on the target contract without throwaway intermediate shims. Run the strongest static typechecker/compiler plus manual audits for reflective, dynamic, string-built, or build-excluded references. If a blocker surfaces mid-cutover outside scope, restore the entire cutover to baseline rather than shipping half-migrated code.
4. Rewrite tests to assert the new contract with independent oracles at the consumer seam and delete tests whose sole subject was the retired path.
5. Purge dead imports, types, dependencies, config keys, env vars, and doc pointers until exact-symbol search across the tree returns empty (`exit 1` residue, `exit 2` broken build, `exit 3` stalled migration, `exit 0` clean cutover).

Report blast-radius manifest, deleted surfaces, migrated callers (including dynamic/reflective checks), test updates, zero-residue verification plus revert commit range, and exit code.
