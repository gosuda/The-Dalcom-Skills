---
name: sync-docs
description: 'Use when a behavioral diff may have left docs or CHANGELOG stale. Applies only safe fixes. Not for extracting durable decisions or verifying active contracts and ADRs against code: use docs-practices. Not for steering a document toward a target state you name: use writing-for-agents for agent-read documents or docs-writing for others. Not for roadmap drift: use drift-detect.'
---

# Sync docs

Detect documentation and `CHANGELOG.md` drift caused by behavioral code diffs (`report` default) and apply at most two mechanical `HIGH`-certainty fixes (`apply`). Local reversible doc edits + JSON fix ledger only; bidirectional contract/ADR audits route to `docs-practices`, doc authoring to `writing-for-agents`/`docs-writing`, and roadmap drift to `drift-detect`.

## Procedure

1. Bind `Mode` (`report` | `apply`), `Scope` (`recent` default, `before-pr`, or explicit `all`), and `Base` (explicit ref -> resolved default branch -> `HEAD~5` for `recent`; stop on empty diff or ask on ambiguous base).
2. Extract changed source/config/manifest coupling terms (stems, paths, imports, public symbols via codegraph or syntax fallback at `MEDIUM` cap; `references/doc-issues.md`), search live docs (`README.md`, `CHANGELOG.md`, `docs/**/*.md`, root `*.md`) with two distinct passes, and grade `HIGH | MEDIUM | LOW` (skipping generated/vendored/historical-snapshot docs unless scoped).
3. In `apply` mode, edit only `HIGH`-certainty: (a) product/package semver lines matching manifest versions (`references/detection-recipes.md`; never Go tags, dates, ports, API versions, or image tags) and (b) a minimal commit-cited bullet under `## [Unreleased]` in existing `CHANGELOG.md`, re-reading and reverting to flag-only on any mismatch. Flag all other drift (removed/renamed exports, import paths, stale examples, dead-code docs) with `reasonFlagOnly`, separating current truth, compatibility floors, and historical claims (`git cat-file blob <rev>:<path>`), surfacing source contradictions for human ruling, and checking cited counts/commands/runnable examples against their real producer + exit status. Return the JSON fix ledger (`opCell`, `scope`, `base`, `changedCode`, `relatedDocs`, `fixesApplied`, `flagged`).
