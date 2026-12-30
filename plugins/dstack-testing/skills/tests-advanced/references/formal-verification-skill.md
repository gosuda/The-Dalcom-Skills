# Formal verification skill

Verify one high-consequence, under-tested property of target-repo code over a stated scope and leave a rerunnable project-local skill at `skills/verify-<property>/` inside the target repo (never inside this plugin tree). Local reversible verification files only: never mutate product code (except a disposable can-fail check inside a clean scratch copy/worktree that never touches dirty edits, unless asked to fix) and require explicit approval before any remote, tool-install, or irreversible action.

Mode selection: run `create` when no project verifier skill exists (`upkeep` with none stops and routes to `create`); run `upkeep` when one exists (ask if multiple match): `in sync` (unchanged & passes), `updated` (verification updated to code change & passes), `bug` (current code violates property; may co-occur with `updated`), or `blocked` (exact blocker; `sync` commit unmoved).

## Establish what the checker ran

Pin revision, property/module inventory, per-module complexity caps, bounds, time/memory limits, and exact launcher/compiler/solver digests in the child environment (halt on mismatch; never alter production pins/locks). Build/extract in private dirs after checking free disk/inodes, keeping logs outside scratch trees and comparing regenerated models against the pinned source revision (matching bytes prove freshness, not correctness). Require positive verified counts for every named module/property, configured bounds, and child terminal summaries (parse/typecheck/smoke runs or missing child logs = `unknown`; check premise satisfiability and non-circularity).

## Classify a failed property

Before assigning a defect or revising a failed check, start a new read-only reviewer. Send the artifact, rubric and sources only: the property, bounds, counterexample, current contract, covered source changes and replay evidence. Ask whether the execution is possible in the current code and violates the promise, or whether the check is obsolete or models an impossible step. Strip author rationale, preferred conclusions and debate. Omit prior verdicts unless auditing that verdict. Never self-review. External sends need separate authorization.

Check launch settings and inherited instructions. If dispatch fails, times out, returns nothing or shows unverified separation, bias or unknown influence, retry once with a new reviewer and the same neutral input. If the retry fails or no reviewer is available, record `not run`, retain partial evidence, block the dependent decision and leave its sync commit unmoved. Never retry a disagreement or count a missing result as a pass.

Require the classification to cite the decisive step and contract clause. Treat an incomplete tool run as blocked, not as evidence that the property failed. The parent acts on the evidence and reruns any corrected check.

## Target, tool, cold-runnable skill, and can-fail proof (`create`)

- Target & tool: take the user-named area or top `harm x test-gap` path (ordering, retries, state machines, parsers, concurrency, unsafe/numeric edges), stating property and user harm in one plain code-grounded sentence each. Pick model checking for event-order races, code verifiers for all-input safety/shape (or generated-input testing on real code when no language verifier exists—never hand-modeling functions), or deductive proof for unbounded size, recording `(tool, version, fit)`.
- Skill contract (`skills/verify-<property>/SKILL.md`): real repo commands/paths/symbols (zero placeholders), property + harm sentences, covered `file:function` inventory, last `sync` commit, single fast rerun command with pinned tool version, per-claim bounds/assumptions, real-code trace replay guide, and sync-advance rule.
- Can-fail gate: break the property inside a clean scratch copy/worktree of real code, run the generated skill cold to prove it catches the break, delete the scratch break, and confirm clean-tree recovery (never weaken properties; classify pre-existing failures above and report defects without quieting checks).

## Upkeep after intervening commits (`upkeep`)

Run each check once before edits, then inspect all `sync..HEAD` diffs across covered files (tracking renamed/split/relocated functions and new writers to guarded state): classify changes by code effect as `no effect`, `description stale` (split/merged steps, branch/guard/range edits), `promise changed on purpose` (documented in doc/test/changelog/commit -> record old+new property), or `promise possibly broken`. Replay and classify any failure above before editing checks; update models from code without shrinking bounds silently; re-prove can-fail in a clean scratch copy/worktree; for confirmed bugs, report introducing commit, code-level trace, 1-sentence harm, and optional non-invasive repro under `skills/verify-<property>/`; advance `sync` commit only on unblocked verified checks and cold-run the updated skill once. Note explicitly whenever a pre-update pass failed post-update due to a stale model.

Return artifact paths, property + harm, pinned tool/version/fit, bounds/exclusions, can-fail break proof, per-check outcomes + commits/edits, confirmed bugs (steps, harm, commit), and open coverage gaps.
