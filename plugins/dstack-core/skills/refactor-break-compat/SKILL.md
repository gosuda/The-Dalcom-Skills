---
name: refactor-break-compat
description: 'Use when modernizing APIs, breaking and cutting over exported or internal contracts, removing compat shims, deprecation cycles, or feature flags, or rewriting a subsystem cleanly with zero dual paths. Not for behavior-preserving internal cleanup with unchanged signatures: use simplify.'
---

# Breaking refactors

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

Tear out an old API shape and move every in-scope caller to its replacement in one clean cutover, leaving no shim, deprecation alias, expand-contract bridge, flag, or adapter behind. Target real entropy reduction: collapse parallel representations, legacy modes, and defensive fallback branches into one canonical contract with fail-fast invariants. If the old signature itself must stay unchanged, use `simplify` instead. Everything here is local: writes touch only version-tracked targets, rollback is version control, and nothing reaches the network.

Identify the old surface (exported or internal signatures, compat shims, legacy adapters, feature flags, version gates, deprecation wrappers) and the replacement contract every caller will adopt. Derive routine contract details from call-site usage and types; stop and ask one question only when the desired target contract cannot be inferred from the request and repository evidence, or when the cutover crosses a gated boundary below.

## Name the replacement contract and its proof

Before touching code, write down the consumer contract the replacement satisfies, its trust-boundary parsing and fail-fast internal invariants, and the behavioral proof suited to this target. If no executable or static proof can verify the cutover, stop and name the missing proof in the blocked result. Confirm whether any essential caller behavior lacks an equivalent in the replacement; if an unmigrated out-of-scope consumer or stored-data format depends on a removed capability, stop at the gate below before destroying it.

## Map everything the old shape touches

Enumerate every file, module, and caller of the old shape with `ast-grep` or `rg`. This demolition manifest defines the blast radius: every file and caller to rewrite or delete, every test to migrate or retire, and every flag, alias, or config key going away. For a multi-step cutover with explicit phase boundaries, declare where temporary intermediate breakage occurs before the final atomic verification.

## Gate only stored data, history, and out-of-scope consumers

Execute VCS-recoverable cutovers across interior and in-scope exported APIs directly once the demolition manifest is mapped: do not pause for routine confirmation when all affected callers are migrated in the same change and no stored data is lost. Stop, show the exact consequence and recovery limits, and wait for explicit human confirmation before discarding or migrating stored data at rest, breaking an unmigrated external consumer outside the authorized scope, or taking any irreversible action. Never proceed past a required data or external-consumer gate on silence.

## Cut over atomically: delete, then migrate

Remove the old signatures, compat layers, deprecation annotations, legacy branches, defensive fallback wrappers, and flags used only by the old path. Delete means delete, never comment out and never leave a `Deprecated` forwarding wrapper. Spare any flag that also controls an unrelated live path. Treat deletion and caller migration as one atomic unit: if a gap surfaces mid-cutover, finish inside the authorized scope or restore the affected cutover to the pre-change baseline. A half-migrated tree never ships and never counts as success.

Converge directly on the target contract instead of adding throwaway expand-contract or compatibility code to keep intermediate edits green. Migrate every reference in the manifest to the new contract. After each batch, run the strongest static enumerator the project has (compiler or typechecker, including strict flags). Because static checks miss reflective, dynamically dispatched, string-constructed, config-driven, and build-excluded references, enumerate those explicitly with token search and migrate or gate every match.

## Rewrite the tests to the new truth

Migrate behavioral assertions to the new contract, assert offensive fail-fast rejection of violated preconditions or invariants, and delete tests whose sole purpose was pinning the demolished compatibility path or legacy shim. Where the new contract is thinly covered, add invariant or adversarial tests rather than output snapshots. A suppressed check or zero-matched selection counts as no proof.

## Remove leftover references and dead dependencies

Search for string references, config keys, env vars, doc links, error messages, and import paths naming the old API until the search returns nothing. Remove every import, package, dependency, type, helper, and file that only the old path needed so real structural and state entropy drops cleanly.

## Prove zero residue

Search for every old symbol, flag, alias, and format name; any survivor sends you back to migration. Run full static and runtime verification over the final tree. Where the repository exposes dependency-analysis or schema-check commands, run them to corroborate zero lingering references. Record the commit range that reverts the cutover cleanly.

## What failure looks like

Residue survivors, a broken build, or a stalled half-migration fail the run, and partial results never count as success. Fix forward inside the authorized scope; otherwise restore the whole cutover to baseline, name the exact blockers, and stop with the matching exit: 1 for residue, 2 for broken build, 3 for stalled migration. Zero means a clean breaking cutover: every in-scope caller on the new contract, real entropy reduced with zero shims or deprecation cycles, tests proving the new contract, and the zero-residue search empty.

Report the blast-radius manifest, the deleted artifacts and eliminated state/shim entropy, the caller-migration checklist (naming any gated external consumer or stored-data blocker), the test-rewrite summary, the zero-residue verification with revert range, and the exit code, in that order.
