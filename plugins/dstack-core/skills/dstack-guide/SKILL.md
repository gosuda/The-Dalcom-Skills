---
name: dstack-guide
description: 'Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. Recommends one route and runs none of it. Not for a repository orientation or first contribution: use onboard. Not for proving that no skill covers a job: use retro.'
---

# DStack guide

Recommend one route and execute none of it. Read each candidate's `SKILL.md` (and plugin reference under `references/dstack-*.md` when outside `dstack-core`) before recommending; drop unresolved conflicts.

## Routing procedure

1. State the situation in one sentence and pick one area (main flow, on-ramp, stance, codebase health, writing, skill maintenance, session care, or external plugin).
2. Decide from stated outcome, repo evidence, and narrowest reversible scope. Use `/skill:askme` only for requested interviews or material forks, never routine confirmation. Never list menus of options.
3. Emit one pasteable route in the host's syntax (`/skill:<slug>` default/omp, `/<plugin>:<slug>` Claude Code/Devin, `$<slug>` Codex, `/<slug>` Cursor/Antigravity, `<plugin>:<slug>` Hermes; install missing plugins with `claude plugin install <plugin>@dstack` or `codex plugin add <plugin>@dstack`). Stack compatible skills on one line (e.g., `/skill:autopilot /skill:askme`, `/skill:autopilot /skill:fan-out`). Mark `disable-model-invocation: true` skills `(user only)` and never dispatch them. If no skill fits, route to `/skill:retro` (skill-gap mode).
4. Stack a stance only when requested or needed to prevent bloat, symptom patching, or unproved claims.
5. Stop after recommending: run no commands, install nothing, dispatch no workers. Routine requested pushes, PR/MR writes, watch repairs, replies, and thread resolutions run automatically after verification; reserve human gates for out-of-scope consumer breaks, landing, or requested force-push.

Independent/panel orchestration (`orchestrate`, `fan out`, `workflowz`) routes to `/skill:fan-out`; ordered plans route to `/skill:subagent-driven`. Inside an active `/skill:autopilot` run, `orchestrate`, `workflowz`, `continue`, `go`, and `do it now` resume that chain without granting new approval.

## Main flow

1. Ground: `/skill:ground-latest` pins dated stable/LTS versions; `/skill:research` cites official external docs; `/skill:explore` maps this repo; `/skill:source-driven` binds code to docs.
2. Clarify: `/skill:askme` elicits intent/gates; `/skill:exhaustive-coverage` checks state/requirement space coverage read-only; `/skill:architect` designs module boundaries; `/skill:clarify` scans ambiguity; `/skill:decide` resolves and applies one fork; `/skill:autodecide` carries session rules; `/skill:generalize` derives bounded rules from examples.
3. Plan: `/skill:plans` writes non-executing plans; `/skill:plans-thorough` closes every decision with an independent check; `/skill:plans-review` gives a read-only verdict record; `/skill:plans-complete` checks built work against a plan; `/skill:autoplan` runs four-perspective review and persists PASS receipts (`pass_ref`) on frozen plan digests before pairing with `/skill:autopilot`; `/skill:spec-driven` drives spec-anchored cross-module work; `/skill:wayfinder` charts multi-session tickets.
4. Tasks: `/skill:todos-update` handles `TODO ADD:`, pending-item refinement, and plan/tree resync.
5. Execute: `/skill:autopilot` owns bounded local delivery, reviewed plans (`pass_ref` + `artifact_sha256`), `mode:stack` layers, and `autoplan` contract launch; `/skill:subagent-driven` executes ordered tasks with review/simplify gates; `/skill:fan-out` dispatches independent or adversarial panel work; `/skill:do-it-now` finishes authorized scope end-to-end; `/skill:no-micromanage` delegates offensive/breaking changes by contract; `/skill:no-check` (user only) defers checks until all edits finish.
6. Clean: `/skill:purge-slop-docs` removes duplicate prose with link checks; `/skill:tests-purge-unneeded` drops redundant tests; `/skill:tests-practices` drives slice TDD; `/skill:no-naive-test` enforces refactor-stable consumer-seam invariants; `/skill:tests-adversarial` hardens error paths; `/skill:reduce-testing-time` speeds suites (`select-only` for read-only check selection); `/skill:simplify` collapses structural entropy (`autodecomplexify` ranks repo-wide causes); `/skill:sync-docs` audits doc/version drift.
7. Verify & ship: `/skill:verification-before-completion` checks claims against fresh outputs (`FAILED` / `UNVERIFIED`); `/skill:reviews` audits one diff/PR/MR (`standard` or `depth`); `/skill:commit` authors atomic local commits on feature branches; `/skill:commit-push-pr` publishes one PR/MR per concern or stack (`no-pull-request` pushes branch only); `/skill:commit-push-current-branch` (user only) pushes the checked-out unprotected non-default branch without a PR; `/skill:autowatch` watches PRs or Main CI under a finite deadline.
8. Close loop & boundaries: `/skill:retro` repairs session friction; `/skill:compound` records generalized invariants; `/skill:handoff` transfers across setups; `/skill:catchup` recovers session status; `/skill:recap-chat-changes` summarizes recent changes.

## On-ramps

- Failures & blockers: `/skill:grill-core` diagnoses and repairs broken existing contracts; `/skill:autopilot` owns changed contracts or full-delivery requests; `/skill:ci-fix` repairs red CI (`fix`, `classify`, `sweep`), while `/skill:watch-and-repair-pr` runs one PR/MR watch cycle; `/skill:unblock` clears stale local blockers or narrows external walls (settling unproved claims goes to `/skill:no-excuses`).
- Hosted feedback & stacks: `/skill:resolve-pr-comments` handles PR/MR threads and comment URLs; `/skill:resolve` handles local/audit/PR feedback (`summary`, `interactive`, `autonomous`); `/skill:review-fix-loop` runs repeated repair batches; `/skill:resolve-merge-conflicts` resolves local or hosted conflicts. Without a named target, hosted tools sweep all open PRs/MRs (including drafts) in parallel; merged targets open or reuse one `followup/` branch/PR for surviving defects. Explicit GitHub stacks route whole-stack review to `/skill:parallel-reviews`, split+issues to `/skill:atomic-issues-and-prs`, and queue/train/stack landing strictly to `/skill:gate-and-merge` (user only).
- Audits, setup, rebuilds & speed: `/skill:audit-project` (`--quick` read-only) hunts bugs; `/skill:security-review` audits security; `/skill:inits` curates `AGENTS.md`; `/skill:setup-repo` and `/skill:strict-validation-setup` configure repo gates; `/skill:breaking-driven` and `/skill:refactor-break-compat` replace bloated interiors and surfaces; `/skill:to-greenfield` lands one offensive replacement, covered shim cut, or public-seam invariant test; `/skill:fromzero` and `/skill:from-first-principles` rebuild from clean pads or primitives; `/skill:deps-upgrade` batches upgrades on green baselines; `/skill:reduce-ci-time` and `/skill:reduce-compile-time` cut pipeline and build latency.

## Stances

| Stance | Skills |
|---|---|
| Less code | `/skill:minimalism-driven`, `/skill:necessary-work`, `/skill:no-comments` |
| Replace over patch | `/skill:offensive-driven`, `/skill:breaking-driven`, `/skill:refactor-break-compat`, `/skill:fromzero`, `/skill:to-greenfield`, `/skill:from-first-principles` |
| Correct by construction | `/skill:type-driven`, `/skill:contract-driven`, `/skill:proof-driven`, `/skill:validation-first-driven`, `/skill:constraint-driven` |
| Tests & evidence | `/skill:no-naive-test`, `/skill:tests-practices`, `/skill:tests-adversarial`, `/skill:exhaustive-coverage`, `/skill:no-excuses`, `/skill:doubt-driven`, `/skill:source-driven` |
| Delegation & boundaries | `/skill:no-micromanage`, `/skill:tasty-abstraction`, `/skill:complexity-grill` |

## Codebase health, writing, skills & session care

- Health: `/skill:codebase-design` (cut-first design), `/skill:architecture-simplification` (approved layout cuts), `/skill:organize-directories` (history-preserving moves), `/skill:guillotine` (cross-artifact dead-surface cuts), `/skill:docs-practices` (contract/ADR sync), `/skill:sloplint` (code-slop audit).
- Writing & ideation: `/skill:unslop` (strip prose AI tells), `/skill:writing-for-agents` (agent docs/skills), `/skill:show-me` (read-only diagrams/tables/mockups), `/skill:brainstorm` (interactive refinement), `/skill:ideate-multiple-agents` (multi-generator ideation), `/skill:skill-scanner` (skill security audit).
- Session care: `/skill:enforce-workflow-constraints` (user only), `/skill:let-fate-decide` (user only).

## Other plugins

Read the matching `references/dstack-*.md` file (`dstack-planning`, `dstack-code`, `dstack-review`, `dstack-testing`, `dstack-git`, `dstack-run`, `dstack-infra`, `dstack-security`, `dstack-research`, `dstack-knowledge`, `dstack-learn`, `dstack-skills`, `dstack-writing`, `dstack-design`, `dstack-typescript`, `dstack-native`, `dstack-rust`, `dstack-performance`, `dstack-marketing`).
