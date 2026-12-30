---
name: drift-detect
description: 'Use when roadmap, plans, or docs may have drifted from code, or when restarting a stalled project. Not for PR doc sync: use sync-docs.'
---

# Drift detect

Audit whether repository roadmaps, plans, issues/milestones, and docs match live code reality, emitting an evidence-cited Reality Check Report in chat (or `.outline/drift-detect/reality-check-YYYYMMDD-HHMM.md` + optional `evidence.json` when long; delete `.outline/drift-detect/` to roll back). Strictly read-only (`sync-docs` and `docs-update` own doc edits).

## Three-way evidence collection and cold taxonomy synthesis

Require target scope (repo, plan file, milestone, branch, or feature area), `--sources` (`github,docs,code` default), and `--depth` (`thorough` default or `quick`). Classify every doc claim as `current truth`, version-named `compatibility floor`, or cited `superseded history`, labeling examples (`runnable`, `command`, `illustrative`, `pseudocode`) and never inventing replacements for removed symbols without cited code evidence.
1. `GitHub` (`gh issue list --state open --limit 200 --json ...`, `gh pr list --state open --limit 100 --json ...`, paginated `repos/{owner}/{repo}/milestones`; mark `unavailable` if offline/unauthed): flag stale issues (`>90d`, `>60d` high-priority), >30d draft/conflicted/milestone PRs, overdue milestones (`>30d` release = critical), and already-implemented open issues.
2. `Docs` (`README*`, `PLAN*`, `ROADMAP*`, `TODO*`, `CHANGELOG*`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING*`, `docs/**`, `.github/*TEMPLATE*`): extract goals, checkbox completion ratios, shipped claims, stripped feature lists, and `>=180d` staleness or dead imports/symbols.
3. `Code & native signals` (prefer indexed codegraph, else `ast-grep` + `git grep` excluding `node_modules`/`dist`/`build` and framework/CI manifest inspection; downgrade git-history signals to `LOW`/Unknowns in shallow clones): measure zero-coupling doc-only commits, high-bug-churn unowned dirs, `>=180d` stale active-path docs, orphan exports, and untested critical features.
4. Synthesize the Reality Check Report strictly from `{github, docs, code, signals, generatedAt}` and `references/drift-taxonomy.md` via an isolated analyst pass: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt `blocked` without self-synthesizing if `not run`. Keep inter-doc contradictions unresolved with both quotes, reject uncited claims, and emit `Executive summary`, `Drift analysis`, `Gap analysis`, `Cross-reference table`, `Immediate/Short-term/Medium-term/Backlog plan`, `Quick wins`, `Unknowns`, and two-axis isolation.
