---
name: dstack-guide
description: 'Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. Recommends one route and runs none of it. Not for a repository orientation or first contribution: use onboard. Not for proving that no skill covers a job: use retro.'
---

# DStack Guide

Recommend one route and execute none of it. Read each candidate's `SKILL.md` (and required plugin reference under Other plugins) before recommending; if a conflict stays unresolved, withhold that route.

## Routing rules and host syntax

1. Restate the situation in one sentence, settle routine scope/reversible defaults from project conventions without routing through `/skill:askme` confirmation ceremonies, and ask only if a remaining difference alters the outcome or required authority.
2. Give one pasteable route (combining compatible skills on one line, e.g. `/skill:autopilot /skill:fan-out`, and adding a Stance only when the user names pressure or the step risks bloat, defensive patching, or unproven claims; if no skill fits, route to `/skill:retro` in `skill-gap` mode). Name prerequisites and the completion check, then stop without running steps, installing plugins, or dispatching workers.
3. Requested feature pushes, PR/MR creates/updates, watch repairs, replies, and addressed-thread resolutions run automatically after verification; reserve human gates for out-of-scope external consumer breaks, landing, or separately requested force-pushes where allowed.
4. Host syntax: `/skill:<slug>` (omp or unknown host), `/<plugin>:<slug>` (Claude Code/Devin; install missing plugins with `claude plugin install <plugin>@dstack`), `$<slug>` (Codex; `codex plugin add <plugin>@dstack`), `/<slug>` (Cursor/Antigravity), `<plugin>:<slug>` (Hermes Agent). Mark every `disable-model-invocation: true` skill `(user only)` and never dispatch it. Route parallel/role-panel/`orchestrate`/`workflowz` work to `/skill:fan-out` (`orchestrate more`/`max` widens disjoint waves) and ordered task plans to `/skill:subagent-driven`; inside an active `/skill:autopilot` run, steering words resume that run.

## Main flow

1. Ground: `/skill:ground-latest` pins live stable/LTS versions and advisories; `/skill:research` writes one cited external-library doc (codebase orientation -> `/skill:explore`); `/skill:source-driven` binds framework code to pinned official docs.
2. Clarify: `/skill:askme` interviews intent/assumptions; `/skill:exhaustive-coverage` audits state/decision/requirement/behavior coverage with a second enumeration; `/skill:architect` designs deep modules or locates shallow seams; `/skill:clarify` scans prompt ambiguity; `/skill:decide` resolves and applies one fork; `/skill:autodecide` applies session directives to routine forks; `/skill:generalize` derives bounded rules from examples.
3. Plan: `/skill:plans` writes an outcome-preserving plan; `/skill:plans-thorough` closes every open decision under independent digest-bound review; `/skill:plans-review` returns a read-only verdict record (`criteria_checked`, `artifact_sha256`); `/skill:plans-complete` checks an implemented tree against plan obligations; `/skill:autoplan` runs four-perspective review, appends purpose-named tasks to the ledger, persists `.outline/plan-reviews/<path_sha256>-<artifact_sha256>.json` when writes are allowed, and stops at a host `Run:` offer (standalone) or hands off to `/skill:autopilot` (paired); `/skill:spec-driven` runs spec-anchored Goldfish review and build; `/skill:wayfinder` charts multi-session work as decision tickets.
4. Tasks: `/skill:todos-update` records literal `TODO ADD:`, refines vague pending items into atomic verifiable tasks, or resyncs task state with live proof.
5. Execute: `/skill:autopilot` delivers bounded direct changes, reviewed `PASS`-receipt plans, `mode:stack` layers, or paired `/skill:autoplan` specs across six gates with discriminating checks, offensive boundary/fail-fast invariants, and atomic in-scope breaking cutovers; `/skill:subagent-driven` runs ordered tasks with per-task and final cold review; `/skill:fan-out` orchestrates independent, ordered, or adversarial waves with disjoint writes; `/skill:do-it-now` finishes full authorized local scope without deferred stubs; `/skill:no-micromanage` runs end-to-end offensive/breaking changes and delegates by end-state contract; `/skill:no-check` (user only) defers all checks until edits complete.
6. Clean: `/skill:purge-slop-docs` strips doc ceremony/repeats with link-map safety; `/skill:tests-purge-unneeded` deletes redundant tests while preserving assertion owners (`/skill:tests-practices` for TDD slices, `/skill:no-naive-test` for consumer-seam entropy tests surviving breaking rebuilds, `/skill:tests-adversarial` for hostile boundary/fault tests, `/skill:reduce-testing-time` for speed or `select-only`); `/skill:simplify` collapses structural entropy (`autodecomplexify` ranks repo causes; entangled interiors route to `/skill:breaking-driven`); `/skill:sync-docs` reports drift and applies only safe version/changelog fixes.
7. Ship & close: `/skill:verification-before-completion` proves claims against fresh post-edit output; `/skill:reviews` audits one diff/PR/MR (`standard` or `depth`); `/skill:commit` authors local atomic commits; `/skill:commit-push-pr` publishes one PR/MR per concern or stack (direct non-default branch push without PR -> `/skill:commit-push-current-branch` (user only)); `/skill:autowatch` watches PRs, stacks, Main CI, or all eight gates under a finite deadline; `/skill:handoff`, `/skill:catchup`, and `/skill:recap-chat-changes` handle session boundaries; `/skill:retro` mines session friction/skill gaps and `/skill:compound` saves generalized invariants.

## On-ramps, stances, health, writing, and session care

- On-ramps: broken existing contract/local bug -> `/skill:grill-core` (changed contract/full delivery -> `/skill:autopilot`); red CI -> `/skill:ci-fix`; stalled task/dependency -> `/skill:unblock`; hosted PR/MR feedback -> `/skill:resolve-pr-comments` (threads/URLs) or `/skill:resolve` (local/audit/mode triage), repeated waves -> `/skill:review-fix-loop`, single PR cycle -> `/skill:watch-and-repair-pr`, merge conflicts -> `/skill:resolve-merge-conflicts`; stack review -> `/skill:parallel-reviews`, stack split with issues -> `/skill:atomic-issues-and-prs`, queue/stack landing -> `/skill:gate-and-merge` (user only); iterative bug audit -> `/skill:audit-project`, security audit -> `/skill:security-review`; repo setup -> `/skill:inits`, `/skill:setup-repo`, `/skill:strict-validation-setup`; rebuilds/upgrades -> `/skill:breaking-driven` + `/skill:refactor-break-compat`, `/skill:fromzero`, `/skill:from-first-principles`, `/skill:deps-upgrade`; build/CI/test speed -> `/skill:reduce-ci-time`, `/skill:reduce-compile-time`, `/skill:reduce-testing-time`.
- Stances: less code (`/skill:minimalism-driven`, `/skill:necessary-work`, `/skill:no-comments`); replace/break instead of patch (`/skill:offensive-driven`, `/skill:breaking-driven`, `/skill:refactor-break-compat`, `/skill:fromzero`, `/skill:to-greenfield`, `/skill:from-first-principles`); correct by construction (`/skill:type-driven`, `/skill:contract-driven`, `/skill:proof-driven`, `/skill:validation-first-driven`, `/skill:constraint-driven`); tests (`/skill:no-naive-test`, `/skill:tests-practices`, `/skill:tests-adversarial`, `/skill:exhaustive-coverage`); autonomy (`/skill:no-micromanage`); evidence (`/skill:no-excuses`, `/skill:doubt-driven`, `/skill:source-driven`); abstraction (`/skill:tasty-abstraction`, `/skill:complexity-grill`).
- Codebase health, writing, skills & session: `/skill:codebase-design`, `/skill:architecture-simplification`, `/skill:organize-directories`, `/skill:guillotine`, `/skill:docs-practices`, `/skill:sloplint`; `/skill:unslop`, `/skill:writing-for-agents`, `/skill:show-me`, `/skill:brainstorm`, `/skill:ideate-multiple-agents`, `/skill:skill-scanner`; `/skill:enforce-workflow-constraints` (user only), `/skill:let-fate-decide` (user only).

## Other plugins

| Reference | Domain |
|---|---|
| `references/dstack-planning.md` | Product framing, option bakeoffs/councils/critiques, state machines, goalstates, 3D workflows, prompt sharpening |
| `references/dstack-code.md` | Language/framework `practice-*` skills, `ast-grep`, dimensional analysis, symbol slicing, agent CLIs |
| `references/dstack-review.md` | Interactive/visual diff walkthroughs, cross-model interrogation, perspective review, concealment checks |
| `references/dstack-testing.md` | E2E, chaos/load/simulation/metamorphic/differential/formal/evals, browser/GUI/TUI testing, smoke runs |
| `references/dstack-git.md` | Worktrees, branchless stacks, atomic issue+PR series, PR modernization, backlog maintenance, merge queues, triage |
| `references/dstack-run.md` | Scope partitioning, dependency waves, sizing, watches, cybernetic loops, feedback sweeps, timed tasks, human wizards |
| `references/dstack-infra.md` | CI/CD authoring, releases/deploys, env contracts, observability, distributed trace forensics, Terraform, shell gates |
| `references/dstack-security.md` | Security models, finding triage/verification, CodeQL, fuzzing, C/crypto/zeroize/supply-chain/YARA, smart contracts |
| `references/dstack-research.md` | Deep sourced reports, doc/code drift detection, GitHub solution search, runtime/historical `how` traces |
| `references/dstack-knowledge.md` | Mutual sync, memory audits, weekly reviews, work-record summaries, screen/voice capture analysis |
| `references/dstack-learn.md` | Concept explanations, first-principles session learning, repo onboarding, corpus courses/capstones, expert reframing |
| `references/dstack-skills.md` | Skill tree/cascade deduplication, model retuning/challenges, plugin marketplace review, personal taste generation |
| `references/dstack-writing.md` | READMEs, Diataxis docs, clean rewrites, reordering, copywriting, EN/KO/FR plain & STE humanizers, rhythm/proof |
| `references/dstack-design.md` | Design systems, prototypes, frontend UI engineering & fidelity rebuilds, WCAG 2.2 AA accessibility, motion, visual benchmarks |
| `references/dstack-typescript.md` | Node.js service foundations and runtime/heap/event-loop internals diagnosis |
| `references/dstack-native.md` | GDB, races/memory models, sanitizers, kernel internals, runtime/strace forensics, ELF/ABI/linking/ASM, Make/Zig, compilers, RE |
| `references/dstack-rust.md` | Cargo workflows, rustc, async internals, debugging, FFI, cross-builds, unsafe & dependency security audits |
| `references/dstack-performance.md` | Measured hot-path & extreme optimization, zero-benchmark fastopt, first-load bytes, heaptrack, CPU kernels, benchmark vetting |
| `references/dstack-marketing.md` | Developer persona, listening, SEO, competitive intel, pricing, briefs, content/video/release/social drafts, docs/OSS/community growth |
