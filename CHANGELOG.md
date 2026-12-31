# Changelog

All notable changes to The Dalcom Skills will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.1.13] - 2026-12-30

### Changed
- Shortened `practice-*` skill headings (`Pins`, `Verify`, `References`) and added a single offensive boundary-parsing and atomic in-scope breaking-cutover rule across all 39 `practice-*` skills.
- Tightened subagent, review, and skill prompt templates plus single-sentence fresh-context reviewer handoffs across registered skills.
- Cut remaining prose ceremony, redundant framing, and filler across all 40 `practice-*` skills, large workflow/git/writing skills, `AGENTS.md`, `system-prompt-baseline.md`, output-style preambles, and verbose non-practice `references/*.md` files while preserving routing, CLI contracts, schemas, isolation blocks, and offensive breaking-driven cutover rules.

## [3.1.12] - 2026-12-30

### Changed
- Stripped prose ceremony, meta-maintenance boilerplate, and duplicated `Autonomy:` lines across skills, prompt templates, `system-prompt-baseline.md`, and all six output styles.
- Aligned skills and prompts to enforce offensive programming (parse once at trust boundaries, trust types inside, fail fast on broken internal invariants) and atomic breaking-driven cutovers across interior and in-scope exported APIs with zero compatibility shims, expand-contract phases, or deprecation cycles.

## [3.1.10] - 2026-12-28

### Changed
- Simplification and purge skills now follow each cut to the code, tests, setup, and prose it leaves unused. They stop when no further removal is justified within the requested scope.

## [3.1.9] - 2026-12-28

### Added
- Users can select `no-check` to defer tests and validation across all workers until the full change is ready. Final verification remains required.

## [3.1.8] - 2026-12-26

### Fixed
- `ci-fix` and `watch-and-repair-pr` now distinguish pending, skipped, missing, and unavailable PR checks from failures. The JSON inspector returns one verdict for the inspected head on each path.

## [3.1.7] - 2026-12-26

### Fixed
- `ci-fix`, `autowatch`, and `review-fix-loop` now check the live branch before and after collecting CI results. They reject incomplete or duplicate evidence and do not select a repair for an outdated commit.

## [3.1.5] - 2026-12-22

### Added
- Installation notes on keeping skill descriptions visible to the model. Codex hides them by default, and Claude Code drops them when its skill list is too long.

### Changed
- `commit-push-pr` publishes one pull request per concern by default: independent pull requests when they cannot conflict, and a stack when they depend on each other. Ask for a single pull request to keep them together.
- Shortened the shared doctrine and wrote it in plain wording for current models. It has one gate for irreversible actions and one testing charter, and it no longer asks for written-out reasoning. Ordinary work stays in the main agent unless the user, a loaded skill, or an output style asks for subagents.
- Removed contradictions, repeated rules, and outdated instructions from skills in every plugin, and updated the `dstack-guide` routes to match.

### Fixed
- Checked version pins, APIs, and commands against their official sources on 2026-12-22. Where a current advisory affects a supported release, the skill names the first fixed release, such as Node.js 26.15.1 for CVE-2026-143945.

## [3.1.4] - 2026-12-22

### Changed
- Breaking: Renamed 13 skills for taxonomy consistency. The retired `ui-design` slug is explicitly reinstated while active `design` is retired in the same transaction. Old exact invocations have no aliases:
  - `plan-review` -> `plans-review`
  - `parallel-review` -> `parallel-reviews`
  - `from-first-principle` -> `from-first-principles`
  - `exhaustive` -> `exhaustive-coverage`
  - `node-internals-diagnosis` -> `nodejs-internals-diagnosis`
  - `practice-next` -> `practice-nextjs`
  - `automatic-freeform-graphs-design` -> `freeform-graph-design`
  - `design` -> `ui-design`
  - `taste` -> `taste-audit`
  - `frame` -> `frame-product-idea`
  - `commit-push-current` -> `commit-push-current-branch`
  - `atomic-issues-prs` -> `atomic-issues-and-prs`
  - `chain-vulnerability-scanner` -> `blockchain-vulnerability-scanner`
- Corrected generated display casing for technology names: `Node.js`, `Next.js`, `NestJS`, `FastAPI`, and `TypeScript`.
- Durable receipt and review-comment formats stay byte-compatible: `.outline/plan-reviews`, `producer: "plan-review"`, and the `dstack-parallel-review:v1` comment marker remain stored-data and wire literals, not invocation aliases.

## [3.1.3] - 2026-12-21

### Fixed
- Fixed private GitHub branch checks for `github.com` repositories where an ADMIN GraphQL inventory proves no classic branch protection rules and no rulesets, including inherited rulesets. Any failed, denied, mismatched, incomplete, or ambiguous lookup still refuses the push.

## [3.1.2] - 2026-12-21
### Changed
- Aligned `writing-for-agents` with the explicit peer-orchestration handoff boundary and clarified that paired autoplan and autopilot execution authority comes from implementation intent rather than a skill name.
- Updated the skill lifecycle contract for recorded reinstatement renames that retire the replaced active slug in the same coupled transaction.

## [3.1.1] - 2026-12-21
### Changed
- Breaking: Renamed `autoshot` to `autopilot`. `autopilot` can launch `autoplan` when explicit implementation work needs decision-complete planning first, then executes only the approved digest-bound plan.
- Documented the orchestration-handoff boundary: a caller may invoke a peer skill only when the trigger, exact subject and constraint handoff, authority boundary, and failure behavior are stated.
- Required paired autoplan and autopilot runs to derive execution authority from explicit implementation intent independent of skill names.

## [3.1.0] - 2026-12-19
### Changed
- DStack now checks all open PRs or MRs in scope in parallel by default. Name a single request, comment, branch or stack to narrow the work.
- Requested publication and feedback repairs run without repeated approval prompts. If a target merges, DStack verifies what remains and opens or reuses a follow-up only when needed.

## [3.0.5] - 2026-12-19
### Changed
- Each skill now decides routine details from the requested outcome and verifies the result without pausing for permission. Read-only limits and explicit checkpoints still apply.
- Requested pushes, PR and MR updates, and hosted feedback repairs run automatically after verification, including in batches. Landing and force-pushing require a human decision where permitted.
- If a delivery or hosted repair target has merged, DStack checks the latest target and automatically opens or reuses a follow-up PR or MR for verified remaining work.
- Hosted feedback, CI, watch and conflict workflows default to a parallel pass over all open PRs or MRs in scope. Explicit targets stay narrow. Skill rendering preserves LF and CRLF checkouts.

## [3.0.4] - 2026-12-19
### Changed
- Describe the result and what must stay true to request bounded delivery without naming a skill. Restoring a named failing check stays a narrow repair.

## [3.0.3] - 2026-12-19
### Changed
- Requested PRs and hosted repairs now proceed through verified feature-branch pushes, replies and resolution of addressed threads without repeated approval prompts. Critical decisions and explicit checkpoints stay with the user.

## [3.0.2] - 2026-12-19
### Changed
- `resolve` and `resolve-pr-comments` now share one native GitHub stack procedure. A single comment or PR URL still selects only that target.

## [3.0.1] - 2026-12-19
### Added
- `plans-thorough` revises a plan until each implementation decision has evidence and an independent check passes, or reports the exact blocker. It never executes the plan.

## [3.0.0] - 2026-12-18
### Added
- Added `unblock` in `dstack-core` to verify claimed blockers against live state, clear stale or authorized local obstacles, surface dependency cycles, and narrow genuine external or decision walls to one concrete unblocking action.
- Added repository-root `SOUL.md` explaining what good work means and confirmed project trade-offs.
### Changed
- Breaking: Replaced `autopilot` and `mode:idea` with `autoshot` as the sole local delivery owner. Invoking `autoshot` with only a plan path and no request to execute no longer writes; explicit implementation intent and digest-bound approval are required before edits. Unformed ideas, cross-module specs, and `requirements-only` artifacts route through planning and approval first.
- Breaking: Renamed `parallel-launch` to `fan-out` and folded `orchestration-patterns` (coupling classification and role panels) into `dstack-core:fan-out`. A `dstack-run`-only installation no longer ships `orchestration-patterns`; install `dstack-core` or standalone `fan-out`.
- Breaking: `autowatch` now requires a finite overall deadline before watch dispatch; a tick cap alone no longer bounds an idle provider.
- Breaking: Renamed delivery playbooks `autopilot-full` -> `autoshot-full` and `autopilot-stack` -> `autoshot-stack`. `feedback-sweep` now labels its output as a requirements-only plan and hands it to `autoplan` using the active host spelling, reserving `autoshot` for reviewed execution-ready plans.
- Breaking: Moved reader guides without aliases or redirects: `docs/guides/getting-started.md` -> `docs/guides/first-change.md`, `docs/guides/using-skills.md` -> `docs/guides/invoke-skills.md`, and `docs/guides/workflows.md` -> `docs/guides/choose-work.md`.
- Folded retired skills into their surviving owners: `autoparity` -> `autoshot/references/drift.md` (synced to `autowatch`), `autospecfeedback` -> `autoshot/references/assumption-failure.md` (synced to `subagent-driven`), `abstract-well` -> `tasty-abstraction`, `fix` -> `grill-core`, `todo-add` and `todos-enhance` -> `todos-update`, `why` -> `how`, and `strace-ltrace` -> `runtime-forensics` (`references/strace-patterns.md`). Retained `codebase-design`, `resolve-pr-comments`, and `fastopt`.
- Rebuilt `README.md` around the order-preserving `filter.sh` example.
- Hardened `automaintain`, `review-fix-loop`, `simplify`, `schedule-dependency-waves`, `scheduler`, `verification-before-completion`, `reviews`, `tests-purge-unneeded`, `autoplan`, `accessibility-engineering`, `contract-driven`, `ground-latest`, and documentation-job owners with dated upstream ports (`cursor/plugins`, `garrytan/gstack`, `EveryInc/compound-engineering-plugin`, `mattpocock/skills`, WCAG 2.2, RFC 9110, RFC 9457) and updated `licenses/NOTICE`.
- Amended `docs/specs/skill-lifecycle.md` and `CONTRIBUTING.md` with isolated provisional rename/merge transactions and mandatory substantive `dstack-guide` updates for every skill change.

## [2.2.18] - 2026-12-18
### Fixed
- GitHub stack selection works on Python 3.9. Async merge instructions pin the approved action and check the existing job's head and options before tracking its UUID.

## [2.2.17] - 2026-12-18
### Fixed
- The provider pacing and GitLab review helpers now start on Python 3.9.

## [2.2.16] - 2026-12-18
### Changed
- `review` is now `reviews`. Use `plan-review` for plans and `parallel-review` for a set of issues, PRs, or MRs. Required independent review records when it could not run.
- `lighter-checks` is now `reduce-testing-time` with `select-only`. `simd-intrinsics` is now the `simd-vectorization.md` reference in `optimize-extremely`, `optimize`, and `fastopt`.
- Use `tests-advanced` for the former `agent-evals`, `chaos-testing`, `control-cli`, `differential-testing`, `e2e-light`, `exploratory-testing`, `formal-verification-skill`, `load-testing`, `metamorphic-testing`, `simulation-testing`, and `writing-tla-plus-specs` procedures. Each keeps its name as a Markdown reference. Repeatable desktop and terminal checks use `gui-testing` and `tui-testing`.
- `autowatch` can inspect the full watch scope, including drafts, without changing draft status. A request to automate work does not approve a remote write or a push to the default branch.
- Use a GitHub PR Stack URL or stack number to work through stacked PRs in order. Naming one PR still selects only that PR. Selecting a stack changes neither draft status nor permissions.
- `gate-and-merge` distinguishes [GitHub merge queues](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) and [GitLab merge trains](https://docs.gitlab.com/ci/pipelines/merge_trains/) from a synthetic queue that tests one local integration at a time. Local tests never replace a required queue or train. Report a merge only after the change lands on the target branch. Agents proceed with authorized work without asking again. Required confirmations still apply. Sources checked 2026-12-18.

## [2.2.15] - 2026-12-14
### Changed
- Thirty-four skills gained rules that past agent sessions showed were missing. Each rule was checked against the skill's existing text and reviewed in place before it landed.
- Delegation: `parallel-launch` gives each worker the absolute root of its tree, checks every brief against that tree before dispatch, and keeps partial results when a lane fails. `orchestration-patterns` checks that cited skills and paths resolve for the subagent and applies model choices per named role. `worktree` keeps unfinished work out of `git stash`, which all worktrees of a repository share.
- Autonomy: `do-it-now` dispatches ready work up to host capacity and budget, and asks when you ask to be consulted. `autoplan` writes nothing when you reserve writes until approval. A request that invokes `autoplan` together with `autopilot` hands the plan to `autopilot` without a second approval stop; the gate for outward and irreversible acts still fires.
- Pull requests: `commit-push-pr` moves leftover work to a follow-up once the original request merged. `resolve-pr-comments` restates staged writes after an approval request times out and reports mergeability and CI on the final head. `autowatch` keeps a watch on a named set of pull requests inside that set.
- Evidence: `verification-before-completion` and `no-excuses` count only text the agent saw, and an exact total needs a computed, uncapped count.
- Sharper triggers: `review-fix-loop` now loads for requests to resolve comments, conflicts, and CI failures on all open pull requests in repeated waves. `deps-upgrade` and `plans-complete` no longer load for open pull request repair or for a plan that is still being written. `writing-for-agents` loads for short requests to edit a skill. `autowatch` and `plans` carry the matching boundary.

## [2.2.14] - 2026-12-13
### Changed
- Rust now runs Cargo through `forge` by default. The baseline, the six output styles, `practice-rust`, `cargo-workflows`, and the Rust commands in the other skills say `forge build`, `forge test`, `forge clippy`, and so on. Plain `cargo` stays the fallback whenever `forge` does not work well or the build needs LLVM, such as a sanitizer or a fuzzing build.
- `rust-security` audits with the built-in `forge audit`, and `reduce-compile-time` caches with the Forge store in place of `sccache`.

## [2.2.13] - 2026-12-13
### Fixed
- Added the repository-root Devin meta-plugin: installing `gosuda/The-Dalcom-Skills` now resolves a generated root `.devin-plugin/plugin.json` that requires all 20 plugin modules, so every skill is installable from the repository root instead of only through `plugins/<plugin>` subdirectories.

## [2.2.12] - 2026-12-13
### Added
- Added native Devin plugin support: every plugin now carries a generated `.devin-plugin/plugin.json`, `dstack-core` declares its shared MCP file for Devin, the install scripts and guides install Devin plugins with `devin plugins install gosuda/The-Dalcom-Skills#plugins/<plugin>`, and the retired flat Devin mirror generator is removed.

## [2.2.11] - 2026-12-13
### Changed
- The project is now The Dalcom Skills and the repository moved to `gosuda/The-Dalcom-Skills`. Install commands changed: `plugin marketplace add gosuda/The-Dalcom-Skills`. The marketplace name `dstack` and every plugin name stay the same.

## [2.2.10] - 2026-12-13
### Fixed
- Completed the two component test setups in `practice-svelte` so each acts on the component and asserts a result worked out from its props, and named a test that ends at `mount` or `render` with no `expect` as a test smell.

## [2.2.9] - 2026-12-12
### Added
- Added `practice-powershell` to `dstack-code`: the PowerShell 7.6 and 7.7, Windows PowerShell 5.1, Pester 6, PSScriptAnalyzer, and PSResourceGet changes an agent gets wrong from memory, with check commands that can fail and time-bounded in PowerShell; dated versions, advisories, and sources sit in `references/versions-and-sources.md`.
### Changed
- Rebuilt `practice-sql` for any engine: thirteen safeguards for destructive statements, migrations, and locks, one reference each for PostgreSQL, MySQL and MariaDB, SQLite, and SQL Server, and a reference on SQL lint and migration-safety tools.
- Added branch-loaded references to every `practice-*` skill for practices, common failures, security, concurrency, performance, and testing, each grounded in pages opened on 2026-12-12.
- Changed the default picks: `gglint` for Go lint and `sonic-rs` for Rust JSON. A project that already uses `golangci-lint` or `serde_json` keeps it.
### Fixed
- `atomic-issues-prs` publishes the approved unit commit itself and checks that its only parent is the resolved base tip. A cherry-pick after approval recorded a new commit identity.
- `practice-python` runs `ruff`, `ty`, and `pytest` through `uv run`; `practice-c` passes a clean AFL++ run and fails a failed one; `practice-next` keeps existing manual memo unless its removal is tested.
- `practice-express` and the TypeScript family skills that run `package.json` scripts require consent or a credential-free sandbox on a checkout that is not trusted.

## [2.2.8] - 2026-12-12
### Added
- Added `practice-<name>` skills to `dstack-code` for 27 languages and 12 frameworks. Each holds the renamed or removed APIs an agent gets wrong from memory, the tool picks that are not the obvious default, and check commands that can fail; dated versions and sources sit in `references/versions-and-sources.md`.
- Added `autodecide` to `dstack-core`: it decides every fork by directives the user names, applies the decision without asking, and keeps a ledger.
- Added `cli-for-agents` to `dstack-code`: design and review command-line tools that coding agents can run headlessly.
- Added `recap-chat-changes` to `dstack-core`: a plain-words recap of what changed since the user's last message, with action items.
- Added `trace-forensics` to `dstack-infra`: explains one failed or slow request by ordering its spans, logs, and events across services.
- Added `release-and-deploy` to `dstack-infra`: ships a merged or ready change to running users through release gating and the repository's publish mechanism.
- Added `reframe` to `dstack-learn`: names the established expert terms for what the user builds and borrows analogies from neighboring fields.
- Added `runtime-forensics` to `dstack-native`: finds the cause of a live or reproducible process fault from debugger, profiler, dump, logs, and process state.
- Added `benchmark-checklist` to `dstack-performance`: vets a benchmark number, speedup, or regression claim before it is reported.
- Added `sharpen` to `dstack-planning`: deepens a task or prompt with domain-expert practices and primary sources instead of making it bigger.
- Added `why` to `dstack-research`: answers why code, a design choice, a threshold, or a regression works as it does, with cited decisions.
- Added `formal-verification-skill` to `dstack-testing`: a reusable project-local skill that states one property over a stated scope and checks it with a model checker, prover, or code verifier.
### Changed
- Renamed `idiomatic-rust`, `production-go`, and `typescript-best-practices` to `practice-rust`, `practice-go`, and `practice-typescript` and moved them to `dstack-code`. `practice-typescript` now covers JavaScript and Node.js.
- Merged `make-pr-easy-to-review` into `commit-push-pr` and added review evidence to the pull request body: a screenshot or recording for visible behavior and a D2 diagram rendered to SVG for structure.
- Rebuilt `atomic-issues-prs` in `dstack-git` around a testable definition of an atomic unit, stacked bases, and one approved publication plan.
- Added a stacked-change mode to `autopilot` that never rewrites pushed history and never merges.
- Moved the TLA+ language rules into `writing-tla-plus-specs` and raised its Apalache pin to 0.63.0.
- Folded `behavior-testing` into `tests-practices`; the testing skills and `tests-practices` now report `budget-spent`.
- Ported rules from `cursor/plugins` into the skills that own each idea, including `review`, `interrogate`, `unslop`, `simplify`, and `fastopt`.
- Replaced machine-sounding prose across skill files; rules, limits, and commands are unchanged.
### Removed
- Removed the slugs `idiomatic-rust`, `production-go`, `typescript-best-practices`, `make-pr-easy-to-review`, and `behavior-testing`; the entries above name their successors.

## [2.2.7] - 2026-12-12
### Added
- Added ten testing skills to `dstack-testing`, each with a stated budget that ends the run when it is spent: `e2e`, `e2e-light`, `behavior-testing`, `chaos-testing`, `exploratory-testing`, `load-testing`, `simulation-testing`, `metamorphic-testing`, `differential-testing`, and `agent-evals`.

### Changed
- Made `fastopt` apply the changes that remove work and add no complexity instead of reporting hypotheses only, and pointed the `optimize` and `optimize-extremely` routes at the new job.
- Merged `workflow-evidence-mining` and `skill-gap-finder` into `retro` as the `workflows` and `skill-gap` modes, and made `retro` apply confirmed improvements to skills, instruction files, and setup.
- Moved `deps-upgrade` from `dstack-code` and `ideate-multiple-agents` from `dstack-planning` into `dstack-core`.
- Made `ci-cd` write pipelines that are minimal, fast, and inside a time budget by default.
- Let `fastopt`, `optimize`, and `optimize-extremely` measure on a small set when the full workload or validation run is too heavy, with every such number labeled `small-set`.
- Added a test and CI time budget, a testing-styles reference, and a best-practices reference to `tests-practices`, and made a module split with a complexity and compute budget mandatory in `writing-tla-plus-specs`, `proof-driven`, and `validation-first-driven`.

### Removed
- Removed the `workflow-evidence-mining` and `skill-gap-finder` slugs; `retro` owns both jobs.

## [2.2.6] - 2026-12-12
### Changed
- Limited the `Park UI` pick to the React row of the `system-prompt-baseline.md` picks table and removed it from the TypeScript row, then regenerated the six output styles.

## [2.2.5] - 2026-12-11
### Changed
- Required `askme` to call `ask_question` in the same turn a question batch or frontier is ready, pruned excluded directories during `prism` scans, sharded `ideate-multiple-agents` critic and reviewer pools of more than 40 candidates into 25-item batches, required `autoplan` to inspect the resolved ledger before assigning monotonic task IDs, and added the Depot GitHub Actions CI workflow.

## [2.2.4] - 2026-12-09
### Changed
- Widened the active fan-out on `orchestrate more` and kept the standing width across compaction in `parallel-launch`, and made `todos-update` and `todos-enhance` patch a live tracker instead of replacing it.

## [2.2.3] - 2026-12-09
### Changed
- Added a `Fresh-context reviewer` guard in `system-prompt-baseline.md` requiring a new read-only subagent per review, stripped author claims and reasoning, two-axis isolation reporting (`parent-turn` and `host-instructions`), and retry-once-then-`not run` behavior (#12).
- Added staged Goldfish review (zoom-out, paraphrase-first comprehension, design critic, re-zoom-out on additions, and implementation readiness with an approved plan file write boundary) before human approval in `spec-driven`, and wired `plans` document review state and `review` redirects and deep-mode packets to it (#12).
- Aligned `doubt-driven`, `subagent-driven`, `prism`, `gate-and-merge`, `diamond-task`, `partition-scopes-to-subagents`, and `guardrail-carve-run` with the baseline fresh-context reviewer contract, and bumped `releaseVersion` to `2.2.3` with `google/elephant-goldfish-model` (Apache-2.0) attribution in `licenses/NOTICE` (#12).

## [2.2.2] - 2026-12-09
### Changed
- Added single-line compounded workflow routing examples in `dstack-guide` and `docs/guides/using-skills.md` (#26).
- Added context-sensitive architecture review heuristics in `review` and selective contract and seam rules in `contract-driven` and `architect` (#17).
- Added durable contract/ADR extraction guidance and bidirectional active docs-to-code verification in `docs-practices`, native decision directory respect in `compound`, and routing in `sync-docs` and `dstack-guide` (#18).

## [2.2.1] - 2026-12-09
### Changed
- Moved `resolve-merge-conflicts` from `dstack-git` to `dstack-core` and updated `dstack-guide` routing.

## [2.2.0] - 2026-12-09
### Added
- `security-model` in `dstack-security`, adapted from `getsentry/skills` and
  `openai/codex-security` (Apache-2.0).
- `accessibility-engineering` in `dstack-design`, adapted from
  `addyosmani/agent-skills` (MIT).
- `developer-pricing` in `dstack-marketing`, adapted from
  `jonathimer/devmarketing-skills` (MIT).
- Parallel open and merged PR/MR resolution (`parallel:open` and
  `parallel:merged` via 1:1 auto-followup PRs/MRs) across `resolve`,
  `resolve-pr-comments`, `grill-core`, and `review-fix-loop`, backed by
  `scripts/list-pr-targets.py` for target discovery and stacked
  execution-wave ordering.
- Continuous iterative auto-watch and auto-resolution for PR comments, PR CIs,
  PR merge conflicts, and default-branch Main CI (via 1:1 `ci-fix/` PRs/MRs)
  across `autowatch`, `watch-and-repair-pr`, `ci-fix`, and `review-fix-loop`,
  backed by `scripts/inspect_branch_ci.py` and conflict signals in
  `scripts/list-pr-targets.py`.

### Changed
- Reduced the catalog from 309 to 276 skills and from 22 to 20 plugins: folded
  35 skills across 28 families into 25 existing survivors and three unified targets
  (`memories`, `humanizer-plain`, `humanizer-ste`, for a net drop of 32), retained
  `fix`, `resolve`, and `resolve-pr-comments` as thin routing entrypoints into
  `grill-core`, purged 4 obsolete orphan skills, and imported 3 new skills.
- Retired `dstack-fuzzing` and `dstack-visual`, and moved 7 skills to their
  owning domain plugins (`fuzzing` to `dstack-security`; `compile-3d-workflow`,
  `design-gate-brainstorming`, and `let-fate-decide` to `dstack-planning`;
  `review` to `dstack-core`; `enforce-workflow-constraints` to `dstack-run`;
  `first-load-byte-reduction` to `dstack-performance`).
- Aligned `disable-model-invocation: true` boundaries, marked user-only skill
  pointers in `dstack-guide` and `show-me`, and tightened the `taste` trigger.
- Refreshed upstream adaptations across surviving skills, audited
  `licenses/NOTICE`, and corrected `proof` attribution.
- Deduplicated output-style preambles against `system-prompt-baseline.md`
  (`cascade-dedup`), cleaned authored docs, and verified external harness
  carrier alignment with `just sync-carriers-check`.
- Polished all 276 skills for plain speech, active voice, and
  tool-neutral prose.
- Updated `scripts/check-voice.py` for moved `let-fate-decide` and pruned
  3 redundant self-tests across `check-voice.py` and `check-carriers.py`, and
  linked `docs/specs/skill-lifecycle.md` from `CONTRIBUTING.md`.

### Removed
- Purged 4 obsolete skills: `browser-qa` (`dstack-testing`),
  `decoded-memo-retention` (`dstack-performance`), `issue-triage` (`dstack-git`),
  and `watch-for-harness-mode` (`dstack-run`).
- Removed orphaned `docs/README.md`.
- Removed all `keep-the-why` residue across `retro` (`rationale` mode), `compound` (`mode:interview`, `legacy-keep-why-v0`, `retire_when`, and `workaround`/`incident`/`constraint` rationale types), and `licenses/NOTICE`.

### Skill disposition summary

| Skill(s) | Action | Target or plugin |
|---|---|---|
| `fix`, `resolve`, `resolve-pr-comments` | Routed | `grill-core` (`dstack-core`) |
| `memory-clean`, `memory-update` | Folded | `memories` (`dstack-knowledge`) |
| `humanizer-plain-english`, `humaniseur-fr`, `humanizer-korean-plain` | Folded | `humanizer-plain` (`dstack-writing`) |
| `humanizer-simple-english-asd-ste100`, `humanizer-korean-ste` | Folded | `humanizer-ste` (`dstack-writing`) |
| `code-review` | Folded | `review` (`dstack-core`) |
| `fuzzing-dictionary`, `fuzzing-obstacles`, `libfuzzer` | Folded | `fuzzing` (`dstack-security`) |
| `pr-review-canvas`, `pr-walkthrough` | Folded | `visual-diff-review` (`dstack-review`) |
| `autolearn`, `autoplan-and-autopilot`, `code-simplification`, `leave-only-first-principle`, `recall`, `workflows-driven` | Folded | `compound`, `autopilot`, `simplify`, `from-first-principle`, `catchup`, `parallel-launch` (`dstack-core`) |
| `learning-retrospective`, `marketing-assumption-grill`, `rust-build-times`, `workflow-capacity-audit` | Folded | `retro`, `askme`, `reduce-compile-time`, `reduce-ci-time` (`dstack-core`) |
| `artifact-arena`, `cross-lens-converge` | Folded | `bakeoff`, `prism` (`dstack-planning`) |
| `competitive-content`, `release-promotion` | Folded | `offer-page-brief`, `developer-social-drafts` (`dstack-marketing`) |
| `commit-push-main`, `control-ui`, `fastopt-extreme` | Folded | `commit-push-current` (`dstack-git`), `browser-testing` (`dstack-testing`), `fastopt` (`dstack-performance`) |
| `nodejs-graceful-shutdown`, `typescript-type-hardening` | Folded | `nodejs-service-foundations`, `typescript-best-practices` (`dstack-typescript`) |
| `retune`, `vulnerability-triage-brocards`, `workflow-from-chats` | Folded | `model-retuning` (`dstack-skills`), `triage-security-finding` (`dstack-security`), `workflow-evidence-mining` (`dstack-knowledge`) |
| `browser-qa`, `decoded-memo-retention`, `issue-triage`, `watch-for-harness-mode` | Purged | Retired from catalog |
| `fuzzing` | Moved | `dstack-fuzzing` to `dstack-security` |
| `compile-3d-workflow`, `design-gate-brainstorming`, `let-fate-decide` | Moved | `dstack-visual`, `dstack-design`, `dstack-core` to `dstack-planning` |
| `review`, `enforce-workflow-constraints`, `first-load-byte-reduction` | Moved | `dstack-core`, `dstack-run`, `dstack-performance` |
| `security-model`, `accessibility-engineering`, `developer-pricing` | Imported | `dstack-security`, `dstack-design`, `dstack-marketing` |

## [2.1.25] - 2026-12-07
### Added
- `sloplint` in dstack-core: run the sloplint linter, read its exit status
  and findings, and repair them without changing the gate.
- gglint in `production-go` (dstack-native): `references/gglint.md` covers
  scope, exit codes, rule tokens, and approved exceptions, and the review
  gate runs gglint when the module ships a `gglint.toml` or its CI runs it.

## [2.1.24] - 2026-12-04
### Added
- omp plugin surface. `.omp-plugin/marketplace.json` lists all 22 plugins, and
  each plugin ships `.omp-plugin/plugin.json`, which points omp at the shared
  `mcp.json`. Install with `omp plugin marketplace add gosuda/dstack-skills`
  and `omp plugin install <plugin>@dstack`.

## [2.1.23] - 2026-11-28
### Changed
- Renamed `contraint-driven` in dstack-core to `constraint-driven`.
- Pointed `drift-detect` and `docs-writing` at `sync-docs` for doc sync after a
  code change. Their old pointer named `docs-update`, which is user-invoked, so
  a model following it found no skill it could fire.

## [2.1.22] - 2026-11-24
### Security
- Pinned the `repomix` MCP server in `dstack-core`'s shared `mcp.json` to
  `repomix@1.19.0`. `npx -y repomix` ran whatever the npm registry served at
  session start, so a hijacked or newly published release would run inside
  the agent session with the user's credentials and no change in this
  repository.

## [2.1.21] - 2026-11-21
### Removed
- Dropped the `sequential`, `critic`, and `shannon` thinking MCP servers from
  `dstack-core`'s shared `mcp.json`, so no carrier installs them, and removed
  their routing rules from the doctrine baseline and the output styles.

## [2.1.20] - 2026-11-21
### Changed
- Renamed `ask-dalcom` router skill to `dstack-guide`.
- Added Antigravity (AGY) as the seventh distribution surface with
  `.antigravity-plugin/` manifests and marketplace registry.
- Added Hermes Agent to the CONTRIBUTING.md distribution allowlist and to
  generated plugin README surface lists.

## [2.1.18] - 2026-11-19
### Added
- `reduce-ci-time` in dstack-core rebuilds or tunes one CI pipeline from the
  merge contract and the provider's own numbers. A required gate changes only on
  its own explicit yes.
- `reduce-compile-time` in dstack-core cuts build time by rebuilding the slow
  structure from the build's contract or retuning a sound one, measured by the
  toolchain's own timing report, with notes for Rust, C and C++, Go, TypeScript,
  and the JVM.
- `organize-directories` in dstack-core rebuilds a directory tree from its consumer
  contract into an elegant, well organized, readable, and easy-to-reach layout. Each
  subtree moves atomically with migrated references, provable history, and no
  compatibility residue.
- `ask-dalcom` routes the three skills.

## [2.1.17] - 2026-11-10
### Changed
- Invoking `autowatch` or `watch-and-repair-pr` is now the standing review grant for
  the one pull request or merge request it watches. An open pull request is always
  watched. Each cycle fixes valid review findings, pushes them to the request's own
  branch, replies in the thread, and resolves it; `resolve-pr-comments` takes the same
  grant from those two callers and still asks for exact-text approval when run alone.
  Merging, force-pushing, other branches, and every rate-limit, lock, or policy stop
  stay as before.
- The watch ends only when the request is fully clean: checks pass on the current head,
  no thread is open, and no review is still expected, including a bot that reviewed an
  earlier head or a recent merged pull request of the same repository. A silent
  expected reviewer holds the watch open and is named in the report; a `declined` or
  `needs-human` item ends it as `blocked-with-owner`.
- `ask-dalcom` routes the watch skills with the new behavior.

## [2.1.16] - 2026-11-09
### Changed
- The auto skills share one way to read an invocation. A bare call takes its subject
  from the session, `/skill:` tokens are routing hints, and nudge words resume work.
  Invoking `autopilot` with a plan subject, or `autoplan-and-autopilot` with an idea or
  plan, approves local, reversible work; outward, irreversible, credential, paid, and
  data-at-rest acts still need explicit consent, and a timeout never approves. A halt
  stops new dispatch, and a re-entry resumes from the todo list, ledger, and tree.
  `autowatch` can watch an open pull request through `watch-and-repair-pr`, and
  `autolearn` documents a validator command that resolves.
- `do-it-now`, `parallel-launch`, and `workflows-driven` refuse lanes that identify,
  locate, or profile a private person, and a bare continue keeps a run going until its
  barrier.
- Publish skills treat a timeout as refusal, check a named account, leave user work
  untouched, and resolve the pull request base from the remote. `ci-fix` answers a
  repeated bare call in one line.
- Planning, intent, and posture skills stop on missing input, carry settled answers
  forward, require an opened source before a claim counts as verified, and state the
  todo call shape.
- The Korean writing skills keep the source register, share one verdict vocabulary, and
  hold each shared rule in one place.
- `ask-dalcom` follows each change: the approval forms, steering words inside a running
  chain, the watch-only route, named fan-out widths, the read-only `fastopt`, and the
  Korean skill split.

## [2.1.15] - 2026-11-09
### Added
- `ask-dalcom` routes a situation to the right dstack skills, with one reference per plugin
  and a routes check that fails when the router names a retired skill.

### Changed
- `skill-gap-finder` and `skill-scanner` move from `dstack-skills` to `dstack-core`, so they
  are always installed beside `writing-for-agents`. Invoke them as `dstack-core:skill-gap-finder`
  and `dstack-core:skill-scanner`.
- `autopilot` gates cite receipts, review runs through `code-review` in a fresh context,
  inherited failures are kept apart from new ones, itemized requests count as plans, a host
  preflight runs before execute, and the report ends with a `next:` line.
- `simplify` ends with a `simplify result` block that callers quote as the receipt.
- `grill-core` gains a findings batch path for several findings from one review or verifier
  run.
- `autoplan` and `autoplan-and-autopilot` resolve the ledger path from the project.
- `retro` routes skill checks to environment mode, with a skill verdict block.
- Nine skill descriptions answer the author's habitual phrases, such as orchestrate,
  approved, and resolve new review findings.
- The push skills run `verification-before-completion` first, and `commit-push-pr` names
  `commit-push-current` or `commit-push-main` for current-branch and main targets.
- `workflows-driven` can hold a session-wide fan-out width.
- `subagent-driven` waits for every worker before it finalizes.

## [2.1.14] - 2026-10-31
### Changed
- `autowatch` now watches the whole pull request or merge request, not only CI. Each
  `watch-and-repair-pr` cycle reads checks, review threads, top-level comments, review
  bodies, conflicts, and protection gates, and names each change as an event. New
  feedback goes to `resolve-pr-comments`, a failing check to `ci-fix`, and a conflict to
  the branch-currency step. The watch keeps running until a true stop holds, and the
  `DONE` line reports the watch decision with open review items.

## [2.1.12] - 2026-10-30
### Changed
- `dstack-core` skills renamed: `plan` is now `plans` and `plan-complete` is now
  `plans-complete`. Invoke them as `dstack-core:plans` and `dstack-core:plans-complete`.

## [2.1.11] - 2026-10-30
### Security
- The brainstorm visual probe no longer writes the newest screen's file name into the
  served page or `/version`. Both now carry a version built only from the file's device,
  inode, and modification time, so a file name that holds markup cannot inject script
  (CodeQL `js/stored-xss`).

## [2.1.10] - 2026-10-30
### Changed
- `dstack-writing` skills rewritten for structure and correctness. `humaniseur-fr` replaces
  numbered patterns and fixed quotas with named groups and fixes wrong French guidance; the
  English STE skill drops unverified rule numbers; `good-readme` settles on one section
  order; `copywriting` moves its catalogs into references.
- `humanizer-korean-plain` and `humanizer-korean-ste` are written in the formal polite
  register with English-only descriptions. The plain skill adds plain-language rules
  (everyday words, no hiding euphemisms, legal register kept out of explanations,
  unfavorable terms stated up front) and a Korean machine-style catalog; the STE skill
  adapts the STE writing rules to Korean. Both ban the stock contrast frame, slash pairing,
  and both-sides hedging. Their rationale now lives in `licenses/NOTICE`.
### Added
- Hermes Agent support: every plugin also ships a native Hermes `plugin.yaml` and a shared
  `__init__.py` that registers its skills as `<plugin>:<skill>`. Install one module with
  `hermes plugins install gosuda/dalcom-skills/plugins/<id> --enable`.

## [2.1.9] - 2026-10-30
### Changed
- `sync-outline-skills.mjs` now defaults to the sibling checkout `../dstack`, the renamed
  methodology repository. Pass `--target` for any other location.
- The brainstorm visual probe reads `DSTACK_VISUAL_PROBE_IDLE_TIMEOUT_MS` and
  `DSTACK_VISUAL_PROBE_LIFECYCLE_CHECK_MS`; the `ODIN_*` names are no longer read.
- PR-comment helper scripts create their temporary directories with a `dstack-` prefix.
- Generated skill tables escape backslashes in triggers before escaping `|`.
- Machine schema identifiers (`odin-learning/v1`, `odin.graph/v1`,
  `odin-plugin-catalog/v1`, `odin-slice-packet-v1`, `odin-devin-skill-mirror/v1`) and the
  `odin-spec-*` plan anchors keep their names so existing records and plans stay valid.

## [2.1.8] - 2026-10-30
### Changed
- The project is now Dalcom Skills, built on the DStack methodology. The marketplace
  is `dstack`, and all 22 plugins renamed from `odin-*` to `dstack-*`.
- Install commands changed: `plugin marketplace add gosuda/dalcom-skills`, then
  `plugin install dstack-core@dstack`. Existing `odin-*` plugin IDs and
  `@odin-marketplace` no longer resolve.
- The default output style renamed from `odin` to `dstack`. Map `odin` to `dstack`
  in client settings.
- Catalog tags now use `dalcom` and `dstack`, and the repository metadata points to
  `gosuda/dalcom-skills`.
- Runtime state moved from `.odin` to `.dstack` (including `.dstack/`,
  `.context/dstack/`, and `/tmp/dstack/`); existing local state is not migrated
  automatically.

## [2.1.7] - 2026-10-30
### Added
- `autoplan-and-autopilot` (`odin-core`): combined planning and execution workflow
  that autoplans via `/autoplan` and then executes with `/autopilot`.
- `humanizer-korean-plain` (`odin-writing`): restored from the retired set as
  plain Korean humanizer, reversing the removal of `plain-korean`.
### Changed
- `ste-korean` (`odin-writing`) renamed to `humanizer-korean-ste`.
- Final surface: 304 skills across 22 plugins. `plan` moves to `odin-core` alongside new `tests-practices`, `docs-practices`, and `setup-repo`; `odin-writing` humanizers settle as `humanizer-simple-english-asd-ste100`, `humanizer-plain-english`, `humanizer-korean-ste`, and `humanizer-korean-plain`; `gate-and-merge` covers GitLab merge-request queues alongside GitHub. Empty `odin-agent`, `odin-product`, and `odin-release` shells retire from the catalog with no skill loss.
- GitHub review helpers preserve reply bytes and reject incomplete pagination
  and mismatched mutation receipts. GitLab helpers bind mutations to the
  approved head and require identified, passing required jobs before reporting
  green CI.
- Skills use job-specific prose, semantic artifact names, and independent
  invariant or adversarial test oracles. Documentation and learned rules retain
  material invariants rather than activity records.

## [2.1.6] - 2026-10-30
### Changed
- Skill library reorganization: 657 skills across 28 plugins become 363
  skills across 25 coherent plugins. 307 skills are retained (49 moved to
  their named homes), 333 unused skills are removed, and 17 fold into named
  surviving owners. Six empty plugin shells retire (`odin-critique`,
  `odin-people`, `odin-python`, `odin-apple`, `odin-formal`, `odin-web`);
  three new plugins ship (`odin-rust`, `odin-performance`, `odin-marketing`).
### Added
- 16 restored workflows (including `clarify`, `commit-push-main`,
  `fastopt`, `optimize-extremely`, `grill-core`, `fix`,
  `resolve-pr-comments`, `review-fix-loop`, and `let-fate-decide`) and 40
  accepted new capabilities (including `browser-testing` and the marketing
  portfolio).
### Changed (doctrine and tooling)
- Root `AGENTS.md` rewritten as 65 anchored rules; canonical baseline and
  carriers updated with version pins grounded 2026-10-29. `just render`
  now mirrors compound knowledge copies via
  `scripts/sync-knowledge-copies.mjs`.

## [2.1.5] - 2026-09-26
### Changed
- Eight orchestration skills gain one shared closing chain: Work, then the
  skill's own Review-fix-loop to green (bounded at three fix cycles), then an
  offense-first Aggressive Simplify pass. Covered: `subagent-driven`,
  `workflows-driven`, `work`, `resolve`, `review-and-ship`, `implement-spec`,
  `orchestration-patterns`, and `audit-project`. Each skill keeps its native
  gates and authority; local-only skills stay local.

## [2.1.4] - 2026-09-12
### Added
- `schedule-dependency-waves` (odin-run): orders work units carrying declared
  dependencies into execution waves and detects dependency cycles before
  dispatch.
- `diagnose-wave-stall` (odin-run): classifies a dispatched wave that idles on
  a result that never arrives and names the blocking edge.
- `from-perspective` (odin-critique): one skill taking the seat as an input.

### Changed
- `finish-it-now` is renamed `do-it-now`, restoring the retired name; the
  procedure is unchanged and "finish it now" stays a trigger phrase.
- `gate-file-completion`, `writing-for-agents`, `architect`, and `deslop`
  regain the trigger words `unlazy`, `writing skills`, `codebase design`, and
  `cleanup codebase`.
- 252 cold skills are set slash-only with `disable-model-invocation: true`,
  cutting the autoload catalog from 622 to 362; each stays reachable by
  `/skill:<slug>`.
- Stale version pins corrected to the `<languages>` table: Rust edition 2024
  (`rust-version = "1.85"`, `resolver = "3"`) in `cargo-workflows`. The Python
  floors in `cpu-kernel-authoring` and `gate-file-completion` stay at their
  real requirements (3.11+ and 3.10+); the 3.14 pin is a generated-code target.

### Retired
- `finish-it-now` → `do-it-now`
- `from-breaking-perspective` → `from-perspective`
- `from-business-perspective` → `from-perspective`
- `from-career-perspective` → `from-perspective`
- `from-codebase-perspective` → `from-perspective`
- `from-human-perspective` → `from-perspective`
- `from-impact-perspective` → `from-perspective`
- `from-innovation-perspective` → `from-perspective`
- `from-moat-perspective` → `from-perspective`
- `from-rentseeking-perspective` → `from-perspective`
- `from-skeptic-perspective` → `from-perspective`
- `from-stability-perspective` → `from-perspective`
- `instruction-understanding-gate` → `askme`
- `commit-push` → `commit-push-pr`
- `commit-push-main` → `commit-push-current`
- `capture-isolated-patch` → `worktree`
- `setup-gitignore` → `git-guardrails`
- `setup-pre-commit` → `git-guardrails`
- `resolve-pr-feedback` → `resolve`
- `bus-drivers-i2c-spi` → `device-drivers`
- `device-tree` → `device-drivers`
- `platform-device-model` → `device-drivers`
- `writing-char-drivers` → `device-drivers`
- `ebpf-rust` → `ebpf`
- `hardware-counters` → `linux-perf`
- `rust-sanitizers-miri` → `sanitizers`
- `binary-hardening` → `elf-inspection`
- `datasheet-and-refmanual-reading` → `peripherals-from-datasheet`
- `extremely-optimize` → `optimize`
- `fastopt` → `optimize`
- `fastopt-extreme` → `optimize`
- `all-scenarios-storm` → `plan`
- `plan-review` → `plan`
- `waterfall-guide` → `plan`
- `confirmed-security-review` → `security-review`
- `sharp-edges` → `security-review`
- `build-program-graph` → `project-findings-onto-graph`
- `entry-point-analyzer` → `project-findings-onto-graph`
- `trailmark-structural` → `project-findings-onto-graph`
- `graph-evolution` → `project-findings-onto-graph`
- `variant-hunt` → `project-findings-onto-graph`
- `scaffold-cli` → `scaffold-nextjs`
- `embed-diagram` → `diagramming-code`
- `visualise-widget` → `show-me`
- `architecture-diagram` → `visual-diagram`
- `dataflow-diagram` → `visual-diagram`
- `lifecycle-diagram` → `visual-diagram`
- `sequence-diagram` → `visual-diagram`
- `workflow-diagram` → `visual-diagram`
- `address-sanitizer` → `sanitizers`

## [2.1.3] - 2026-09-09
### Changed
- `compound` now writes its learning records to `docs/solutions/`, the store `autolearn`
  already owns; `docs/knowledge/` is gone. Compound records sit at the top level and the
  category subdirectories stay autolearn's, so each skill reads the other's docs for overlap
  without rewriting them to its own schema. An absent directory is an empty store, created on
  the first approved write, instead of blocking the run.
- `autolearn`'s refresh step names compound's seven-field records as outside the Solution
  schema: it reads them for overlap and never rewrites one or marks it stale for lacking
  `problem_type` or `root_cause`.
- `brainstorm` searches `docs/solutions/` and `plans/` for prior knowledge, collapsing the
  duplicate `docs/knowledge/` read.

## [2.1.2] - 2026-09-07
### Fixed
- `cpu-kernel-authoring`: trial state rejects ids outside `t<number>`, an unknown
  or non-string `best_trial`, and a malformed `baseline_us`. `save` stages into a
  fresh directory and refuses an existing trial directory, so a failed copy never
  deletes prior contents; `save` and `finalize` copy symlinks as symlinks. The
  build validator parses `build.toml` as TOML, reads `cxx-flags`, reports a
  non-table `kernel` value instead of crashing, checks AVX512 flags per
  `[kernel.*]` section, and requires Python 3.11. The profiler rejects
  nonpositive `iters` and negative `warmup`.
- Memory script usage strings name the `.py` files, the Clang hardening example
  matches the GCC linker flags, and the Hub examples pass `version=1`.

## [2.1.1] - 2026-09-05
### Added
- Expanded `odin-native` from 2 to 148 skills: 142 adopted low-level-dev-skills
  entries plus 4 new skills (Rust and Go handbooks, a C hardening baseline, and
  CPU kernel authoring) alongside the 2 existing skills. The CPU correctness
  comparator checks every structured output and uses dtype-specific tolerances
  instead of checking only the first output.
- Renamed `odin-lean` to `odin-formal`, retained `writing-lean-proofs`, and added
  eight formal-methods skills. The plugin now contains nine skills.
- Restored `commit-push`, `commit-push-pr`, `commit-push-current`, and
  `commit-push-main`. The current-branch and default-branch variants require
  explicit human invocation; every push requires approval of its mutation set.
  The tree now holds 703 skills in 28 plugins, up from 545 on the current main branch.

### Migration

| Retired | Successor | Skills |
|---|---|---|
| `odin-lean` | `odin-formal` | 1 of 1; the plugin now covers formal methods beyond Lean |

To find a moved skill's new plugin, look up its slug in `docs/specs/skill-index.md`.
Reinstall a single skill from its new path:

```shell
gh skill install OutlineDriven/odin-claude-plugin plugins/<new-id>/skills/<slug> \
  --agent claude-code --scope user
```

## [2.1.0] - 2026-09-04
### Changed
- Shortened every skill description to at most 200 characters (median 174, down from 269).
  Each keeps its trigger phrases and `Not for` pointer and drops mechanism narration;
  a fresh read-only review of every rewrite restored 95 lost triggers or pointers.
- Folded `setup-tool-credentials` into `setup`: the credentials mechanism now makes `.env` safe
  before writing, validates credential formats, never overwrites existing keys, and verifies
  repository, tool access, and prerequisites.
- Folded `record-design-decisions` into `docs-and-adrs`: resolved codebase terms are routed to
  `domain-modeling`, which owns `CONTEXT.md` and its entry schema, and an unavailable ADR
  directory no longer halts the pass.
- Folded `single-file-html-deck` into `presentation-creator`: the web-deck format now builds one
  self-contained, keyboard-navigable HTML file from caller-supplied brand tokens with a frozen
  pnpm lockfile and browser verification.

### Changed

- Plugins are reorganized by job. Twelve ids that named a tier (`-advanced`) or a
  grab bag (`odin-create`, `odin-loop`) are retired, and twelve job-named plugins
  are created: `odin-critique`, `odin-fuzzing`, `odin-git`, `odin-infra`,
  `odin-knowledge`, `odin-learn`, `odin-people`, `odin-release`, `odin-review`,
  `odin-skills`, `odin-testing`, and `odin-visual`. 442 skills moved by `git mv`:
  225 out of the retired ids and 217 between surviving ids; 275 of them landed
  in the new plugins and the rest in surviving ones. Every skill keeps its slug, and
  the move touched no body except one description (`lockstep-version-guard`, which
  dropped a hardcoded plugin count). The 28
  plugins are ordered in the catalog by workflow with kin adjacent: think, build,
  ship, operate, protect, know, tooling, communicate, stacks. A plugin id now names
  a job or a stack, never a tier; `check-plugin-surfaces` rejects a tier suffix.
- The doctrine cascade is converged. `system-prompt-baseline.md` loses its duplicate
  rule families (delete-not-deprecate into Posture, wrappers into Craft), its
  reading clamp, its `[MANDATORY]`, `[HARD-REJECT]`, `[REJECT]`, and `[INTERNAL]`
  tags, its arrow-chain and pseudo-math jargon, and the harness tool layer, which
  splits into a shared `<change_discipline>` section and a per-carrier
  `<code_tools>` layer. `<languages>` is rewritten to one row per stack: the LTS
  or current-stable target and one first principle. The six output styles carry
  the regenerated tail; the two external carriers are realigned in place.
- Every skill body passed three prose waves and one judgment wave: em-dashes
  replaced by the punctuation their grammatical role needs, incidental harness
  nouns replaced by the mechanism they stood for, stale `packages/` paths fixed,
  the Contract `Authority` row canonized to four leads (`Read-only.`,
  `Reversible local:`, `Human-gated:`, `Remote:`) with each skill's specifics kept,
  a full unslop pass, and a prompt-optimizer audit with one skill-improver cycle
  per skill: 104 audit findings, 60 applied and the rest recorded in the plugin
  reports, plus 34 skill-improver fixes. A pre-push review then
  restored 46 Authority rows the canon had narrowed or widened.
- Four slugs that named an upstream vendor rename to their jobs:
  `sred-project-organizer` to `eligibility-batch-organizer`,
  `sred-work-summary` to `work-records-summary`, `unlazy` to
  `gate-file-completion`, and `slack-qa-investigate` to
  `repo-qa-investigate`.

### Fixed

- `lockstep-version-guard` no longer requires exactly 28 catalog entries; the
  catalog is the member list.
- Install examples name a skill's real plugin (`askme` lives in `odin-planning`),
  the README contents list points only at sections that exist, and
  `docs/specs/skill-lifecycle.md` describes the five dotdir manifests and five
  registries the tree ships.
- `AGENTS.md` names the gate commands (`just check`, `just verify`), the carrier
  generator, the tier-suffix assertion, and the worktree gotcha in the Devin mirror
  target.
- Nine review findings repaired eight skill contracts whose Authority rows
  contradicted their bodies: memory-clean and memory-update claimed version
  control as the rollback for data outside version control;
  github-bug-report-triage, docs-update, saga, and poteto-mode misplaced their
  write or approval boundaries; resolve-merge-conflicts orders
  `git stash drop` after the resolution is committed; and
  influence-and-negotiation permits a conditional sub-step to be skipped with
  a reason.
- `watch-for-harness-mode` regains its no-VCS-commit, no-remote-call,
  no-credential-use, no-published-artifact ban, which the Authority canon had
  compressed to a weaker no-remote-mutation clause.
- cubic P1: `refactor-break-compat` now previews the demolition and waits
  for confirmation before deleting, and deletes only flags used by the old
  path; `gh-review-requests` drops the invalid `requestedReviewers` field;
  `setup-tool-credentials` never echoes a colliding `.env` value and
  refuses to write credentials into a tracked or unignored path.
- Codex P1: the Everyday code changes install row includes `odin-git`; `spec-driven` names
  `odin-testing` for `tdd`; `model-retuning` restores the first-match
  outcome classifier; `retaxonomize-plugins` leaves the generated README
  plugin table to `just render`; tournament failure terminals map onto
  the cascade set (`stalled`, `blocked`).
- Tournament Output listed `capped` and `pending`, terminals no procedure
  step produces. Output now matches the four defined terminals.
- `memory-update` and `memory-clean` claimed `$MEMORY_DIR` is outside
  version control; that is true for the default (gitignored) path and
  false for an override git would track. The resolver refuses a path
  git would track, whether already tracked or merely unignored;
  it canonicalizes a relative override against the caller's directory
  rather than the repository root, and it treats a leading hyphen as a
  pathname.
- A `MEMORY_DIR` override pointing at a directory that does not exist
  now fails the same existence check the derived default always paid;
  the resolver no longer prints a nonexistent path and exits 0.
- `memory-clean` and `memory-sanitize` now call `memory-update`'s
  `resolve-paths.sh`; the extra copies are gone, so a tracked `MEMORY_DIR`
  is refused for sanitize too.
- `pov` now calls `brainstorm`'s repo-profile cache; the extra copies are
  gone.
- `setup-tool-credentials` can start in a directory with no `.gitignore`
  by creating ignore coverage for `.env` after confirmation, and it
  checks tracked vs ignored with `git ls-files` and `git check-ignore`
  rather than ordinary `git status`, which omits ignored files.
- `retaxonomize-plugins` writes catalog entries with `index`,
  `display_name`, `homepage`, and `directory`, the fields the generators
  require.
- `sync-carriers --check` reuses the `check-carriers` audit, so a carrier
  with an unknown section, a missing tool layer, or a malformed overlay
  fails even when shared bodies already match. An overlay-only `<role>`
  is kept and the canonical block is inserted after it. An existing
  non-file `--carrier` override is an error, not a traceback.

### Added

- `retaxonomize-plugins` (odin-skills): moves skills between plugins and creates,
  merges, or retires plugins in a catalog-generated marketplace, then proves the
  gates.
- `scripts/sync-carriers.py`, run as `just sync-carriers`: rewrites each external
  carrier's shared doctrine from the baseline; `--check` is the gate.
- `docs/specs/skill-index.md`, generated by `scripts/render-skill-index.mjs`: one
  row per skill with its plugin and category, the migration index for per-skill
  installs.

### Removed

- `AST-GREP-AGENT-REFERENCE.md`: a third copy of the `ast-grep` reference already
  carried by the `ast-grep` skill and the baseline.
- `docs/specs/graph.yaml` and its pointer in `docs/specs/skill-lifecycle.md`: a
  hand-maintained second model of the tree with no executable consumer.
- The historical 657-skill, 2.0.0 proof blocks in `docs/specs/install-proof.md` and
  `docs/specs/distribution-surfaces.md`, replaced by proofs run against this tree.
- Duplicate root copies of `implementer-prompt.md` and `task-reviewer-prompt.md`
  under `subagent-driven`; only the `references/` copies were cited.
- `setup-benny`: folded into `setup`; the archive-install verification now lives there.
- `setup-pstack`: folded into `setup`; the role-to-model mapping now lives

... [OUTPUT TRUNCATED - 7,306 chars omitted out of 57,234 total] ...

s, and tool descriptions; returns a confidence-ordered report and
  a proposed diff carrying only high- and medium-confidence hunks. Pattern
  groups and keep list in `references/audit-patterns.md`; per-vendor guide
  index in `references/prompt-guides.md`.
- `AGENTS.md` requires the audit on behavior change and at each model release,
  and states the patch-bump rule for `releaseVersion`.

### Changed

- `generate-my-taste`: the influence catalogue heading drops its caps tag; the
  criteria below it carry the reason.

### Removed

- Five retired-campaign write-ups under `docs/solutions/` and `docs/ideation/`.

## [2.0.1] - 2026-09-03

The Agent Plugins surface is retired; four native harness surfaces join the three
existing ones. Every harness now gets its own registry and per-plugin manifest,
all generated from the catalog.

### Added

- Per-plugin manifests for Codex (`.codex-plugin/plugin.json`), Cursor
  (`.cursor-plugin/plugin.json`), Grok (`.grok-plugin/plugin.json`), and Kimi
  (`.kimi-plugin/plugin.json`).
- Registries `.codex-plugin/marketplace.json`, `.grok-plugin/marketplace.json`,
  and `.kimi-plugin/marketplace.json`.

### Removed

- The Agent Plugins surface: `.agents/plugins/marketplace.json` and the 28 root
  `plugins/<id>/plugin.json` manifests.

### Changed

- Codex now loads plugins in Legacy format from `.codex-plugin/plugin.json`;
  `mcpServers` is declared explicitly because the Legacy default filename is
  `.mcp.json` with a dot.
- `policy` is added to `.claude-plugin/marketplace.json` entries so Codex, which
  parses that file, keeps first-use authentication instead of prompting at
  install time.

## [2.0.0] - 2026-09-01

The repository becomes a multi-plugin marketplace. Skills move out of one flat
directory into the plugin that owns them, npm distribution is retired, and the
gate set becomes unconditional.

### Added

- 28 plugins, each carrying its own skills, `plugin.json`, `README.md`, `LICENSE`,
  and `NOTICE`, generated from `catalog/plugins.json` as the single source of
  plugin identity.
- Three marketplace registries generated from that catalog: `.claude-plugin`,
  `.agents/plugins`, and `.cursor-plugin`.
- `docs/specs/graph.yaml`, the structural backbone as a compiled graph, and
  `docs/specs/skill-lifecycle.md`, the skill lifecycle as a state machine.
- `scripts/check-voice.py` and `scripts/check-skill-frontmatter.py`, each carrying
  its own fixtures, plus surface and route checkers. Every gate is
  dependency-free Node ESM or standard-library Python.

### Changed

- Skills move from a flat `skills/<slug>/` root to `plugins/<plugin>/skills/<slug>/`.
  The directory now states which plugin owns a skill; no membership registry
  records it.
- 148 skills become 613, re-derived against a bound contract: each states its
  trigger, authority, side effect, and done condition, and each procedure step
  carries a criterion an agent can check.
- Attribution consolidates into `licenses/NOTICE` with a per-plugin `NOTICE`
  generated beside each plugin.
- Every whole-tree gate runs unconditionally. A `files:` selector on a gate that
  audits the whole tree was a second model of its own dependencies, and it drifted.

### Removed

- `catalog/skill-membership.json` and the flat `skills/` tree it indexed. The
  directory a skill lives in is now the only record of which plugin owns it.

## [1.15.49] - 2026-06-14

### Removed

- **`srgn` purged from tool doctrine**: removed the `srgn` tool from the agent persona/doctrine (`system-prompt-baseline.md` + the cascaded `output-styles/*.md`) and deleted the `skills/srgn-cli` skill. Structural search/rewrite is now served solely by `ast-grep`.

### Changed

- **Enriched `ast-grep` guidance**: replaced the single-line `ast-grep` code-manipulation bullet with a structural reference block (cascaded byte-identically across `system-prompt-baseline.md` and all six output-styles): patterns-are-code (not regex), the metavar table, the two-pass `--json`-disables-`-U` apply gotcha, `stopBy: neighbor` defaults for relational YAML rules, strictness levels, and the `ast-grep`-not-`sg` binary note (Linux `sg`/`setgroups` collision).

### Added

- **`AST-GREP-AGENT-REFERENCE.md`**: self-contained ast-grep field reference distilled from `code-yeongyu/ast-grep-skill`: patterns-as-code rules, metavariable semantics, valid-code fixes, strictness levels, context/selector objects, CLI two-pass apply + debug recipes, YAML rule anatomy with a verbatim `no-console` skeleton, per-language rewrite recipes, and a 14-item pitfalls guide.

## [1.15.43] - 2026-06-05

### Added

**15 skills ported from the `agent-sh` plugin marketplace**: re-homed as native, self-contained ODIN skills. All external dependencies (the `agent-analyzer` binary, `repo-intel.json` cache, editor shims, bespoke JS `lib/`, and opus/sonnet/haiku model routing) are replaced by native tooling: codegraph MCP, `git`/`ast-grep`/`git grep` recipes, repomix, generic ODIN agents, and the `ask` tool. Attribution in `skills/LICENSES.md`.

- `repo-intel`: native repository intelligence (hotspots, coupling, bus factor, bugspots, ownership, entry points) from git history + codegraph; no cache, every signal recomputed on demand.
- `agnix`: native agent-config lint pass (skill frontmatter, CLAUDE.md/AGENTS.md, hooks, MCP, plugin manifests, agent files) graded HIGH/MEDIUM/LOW.
- `deslop`: three-phase certainty-graded AI-slop detection; HIGH-only guarded autofix with test-verify and rollback.
- `sync-docs`: diff-driven doc-vs-code drift detection; safe-fix limited to version bumps + CHANGELOG, everything else flagged.
- `banthis`: persist hard user prohibitions into a managed AGENTS.md/CLAUDE.md section (dep-free node script).
- `drift-detect`: plan-vs-reality reality check across GitHub + docs + code with a prioritized reconstruction plan.
- `audit-project`: iterative multi-agent code audit with a false-positive contract; loops until critical/high findings clear.
- `onboard`: new-codebase orientation tour: bounded context collection, 7-section synthesis, interactive guidance.
- `can-i-help`: route contributors to data-backed contribution opportunities matched to stated interest.
- `learn`: online research → scored sources → summaries-only → RAG-optimized learning guide + retrieval index.
- `system-prompt-curator`: create or improve autonomous-agent system prompts from research-backed principles.
- `skillers`: mine local agent transcripts (sanitized first) into automation recommendations; never auto-creates files.
- `agent-surface-forge` (formerly `enhance`): certainty-graded enhancement of agent, plugin, and instruction surfaces through parallel analyzers; HIGH-only `--apply`.
- `perf-investigate`: self-contained multi-phase performance investigation (baseline → hypotheses → profile → one-change optimization).
- `next-task` (explicit-only): self-contained backlog orchestrator: selects the next task and drives it through isolated git-branchless implementation, review, docs, and verification gates.

## [1.15.29] - 2026-05-15

### Changed

**Output styles**

- `Linus`: register idiom standardized to "code" across body sections and principle lines; cross-domain reach (any work-product: code, analysis, knowledge work, documents, decisions) anchored in the `<role>` block.

## [1.15.28] - 2026-05-15

### Changed

**Output styles**

- `Linus`: generalized register scope beyond code/kernel/C to any artifact-producing work (code in any language, analysis, knowledge work, documents, decisions). Doctrine reframed in the register's own voice without primary-source citations or URLs. Section retitled `# Don't break the consumer's contract` (replaces kernel-specific "we don't break userspace"); section retitled `# Blunt about the work, never about people`. Principle tags `[coding-style]` → `[complexity]`, `[no-typedef]` → `[no-hidden-shape]`; `[no-break]` contract list compressed; cross-domain widening anchored once in `<role>` block per /taste audit (sections B/C/D/E speak artifact-agnostically without per-section domain enumeration). The C linked-list code snippets stay as the canonical teach-by-example, unattributed. Concrete complexity rules (≤3 indentation, ≤10 locals, one-or-two screens) retained; goto-pattern bullet generalized to "centralized cleanup at meaningful labels". Cascade byte-equivalence with `system-prompt-baseline.md` preserved.

## [1.15.27] - 2026-05-15

### Added

**New output styles**

- `Linus`: Linus Torvalds maintainer-reviewer register as a taste qualifier. Applies as a judgment lens on top of any code work: special-case elimination as compression (TED 2016 linked-list doctrine), the "we don't break userspace" contract covenant (LKML 2012-12-23), kernel coding-style discipline (`Documentation/process/coding-style.rst`), blunt about code never about people (LKML 2018-09-16 register-guard). Sixth output-style; fills the taste-and-rejection lens slot left open by the five existing implementer registers (ODIN, AxiomMode, Builder, Duet, Eval). `AGENTS.md` enumeration and cascade-count references updated in the same atomic commit so future canonical edits cannot silently skip `linus.md`.

## [1.15.9] - 2026-05-05

### Changed

- 13 skills: removed `disable-model-invocation: true` per cluster-level auto-invocation decisions: `axiom-mode`, `caveman`, `gh-address-comments`, `gh-fix-ci`, `memory-clean`, `memory-sanitize`, `memory-update`, `request-refactor-plan`, `to-issues`, `to-prd`, `triage-issue`, `ubiquitous-language`, `generate-my-taste/assets/template`. 7 skills retain explicit-only invocation: `ai-collab-protocols`, `edit-article`, `generate-my-taste`, `improve-codebase-architecture`, `strict-validation-setup`, `write-a-skill`, `zoom-out`.

## [1.15.8] - 2026-05-04

### Changed

- 39 skills: added `disable-model-invocation: true` to frontmatter: `ai-collab-protocols`, `ast-grep`, `axiom-mode`, `caveman`, `cleanup-codebase`, `deps-upgrade`, `design-an-interface`, `design-by-contract`, `duet`, `edit-article`, `gh-address-comments`, `gh-fix-ci`, `git-branchless`, `git-guardrails-claude-code`, `github-triage`, `improve-codebase-architecture`, `llm-self-loop`, `memory-clean`, `memory-sanitize`, `memory-update`, `perf-profile`, `pr-merge-base`, `pr-merge-temporal`, `pr-review`, `proof-driven`, `refactor-break-bw-compat`, `request-refactor-plan`, `setup-gitignore`, `setup-pre-commit`, `srgn-cli`, `taste`, `tests-adversarial`, `tests-purge-unneeded`, `to-issues`, `to-prd`, `triage-issue`, `type-driven`, `validation-first`, `write-a-skill`. These skills require explicit `/skill-name` invocation; auto-discovery disabled. 18 cross-cutting verb skills remain auto-discoverable: `askme`, `atomic-commit`, `atomic-commit-and-push`, `contexts`, `debug`, `design`, `explore`, `fix`, `init`, `parallel-launch`, `plan`, `proceed`, `qa`, `research`, `resolve`, `review`, `security-review`, `test-driven`.

## [1.5.2] - 2026-04-20

### Changed

- `duet` skill: added `## VS-gated question protocol [MANDATORY]` section. Every `AskUserQuestion` (Phase 1 elicitation, Phase 2 fork, Phase 3 checkpoint) is now preceded by a compressed visible Verbalized Sampling block (`VS (N→M): 1. ...`). Survivors-only render; weakness/contradiction/oversight stays internal. Phase 2 single-survivor short-circuit defined; Phase 1 and Phase 3 always fire `AskUserQuestion`. >4-survivor cap added. `odin:askme` owns the canonical VS+actor-critic spec.
- `Duet` output style: `# Decisions before prose` updated: VS block is now the only permitted preamble before `AskUserQuestion`. Skill-load block cross-references the VS-gated question protocol section.

## [1.5.0] - 2026-04-19

### Added

**New skills**

- `duet`: two-party working posture where the user is director and the agent is executor. Surfaces every fork, tradeoff, and taste choice via batched `AskUserQuestion` with structural framing, a recommended default, and concrete previews when comparison is visual. Eliminates the review-bottleneck (review distributed across picks, not piled at the end) and prevents codebase-understanding debt (user remembers the architecture because they picked it). Three-phase loop: adaptive intent elicitation → execution with fork-surfacing → irreversible checkpoints.

**New output styles**

- `Duet`: presentation half of the duet posture. Decisions before prose, structural/taste framing first with jargon on demand, concrete previews when comparison is visual, silent mechanics / loud forks, no validation language or recap. Enforces `duet` skill invocation whenever active.

**Skill multi-language expansion (10-language support)**

- `test-driven`: conditionalized test commands across 10 languages (previously single-language lock-in).
- `proof-driven`: replaced Lean 4 default with property-based testing; 10-language support.
- `design-by-contract`: expanded to 10 languages; added verification dispatch; integrated LLM context.
- `type-driven`: removed tool lock-in; 10-language support.
- `validation-first`: removed tool lock-in; 10-language support.

**Skill enhancements**

- `parallel-launch`: refined strategy; added explicit review step between worker phases.
- `refactor-break-bw-compat`: enhanced guide with strategy section.

### Changed

**CLAUDE.md methodology**

- Clarified scope targeting; added post-agent verification step (read back modified files, confirm line-count expectations).
- Refined Verbalized Sampling section: dynamic hypothesis sampling (baseline N≥5, trivial N≥3, high-ambiguity N≥7, architectural N≥10, no hard cap).
- Simplified editing workflow (removed `edit_file` partial-snippet specifics in favor of the general Find → Transform → Verify discipline).
- Updated banned tools list; enhanced token-efficiency guidelines (per-tool flags, discovery-then-targeted-read pattern).
- Revised orchestration and delegation sections: task splitting, parallel vs sequence criteria, delegation mandatory thresholds.
- Revised role/tidy-first/VS sections for clarity.

**Tooling**

- Adopted repository-aware search defaults: `git grep` as primary text-search, `rg` as fallback, `ast-grep` for structural queries, `srgn` for grammar-aware scoped regex.
- Revised `srgn` and `nomino` command documentation (usage, options, glob syntax).

**Output styles**

- `builder`: enhanced communication guidelines for non-technical builders (outcome-first, plain-language, progressive-disclosure).

**Infrastructure**

- Installation script simplified (single-line install).
- `mcp.json` streamlined: cleaner server configuration keys.

### Fixed

- `refactor-break-bw-compat`: replaced stale `git grep` invocations with `rg` where appropriate.

### Removed

**Skills**

- `hodd-rust`, `outline-strong`, `plan-now`, deprecated and replaced by the broader `plan` / `proceed` / language-agnostic skill set.
- `code-simplifier`: merged behavior into `refactoring` agent.

**Hooks**

- `UserPromptSubmit` hook removed (replaced by explicit skill invocation patterns).

## [1.4.0] - 2026-02-25

### Changed

**Agent Consolidation (57 → 46 agents)**

Removed redundancy by merging overlapping agents and eliminating agents outside the code agent scope.

**Created:**

- `devil-advocate` - Adversarial technical challenger for pre-decision challenge (pre-mortem, assumption dismantling, red-teaming)
- `database` - Unified database agent (merged sql-pro + sql-query-engineer + database-optimizer)
- `refactoring` - Full refactoring lifecycle (merged refactorer + refactor-planner + tech-debt-resolver + modernizer)

**Merged/Absorbed:**

- `docs-architect` now absorbs docs and reference-builder capabilities (API references, configuration guides, exhaustive coverage)
- `debugger` now absorbs investigator capabilities (hypothesis-driven debugging, incident investigation, report templates)
- `migrator` now absorbs porter capabilities (cross-platform porting, language transitions, library equivalents)
- `criticizer` rewritten with sharpened identity (severity-driven, post-implementation systemic critique)

**Removed:**

- `docs` (exact duplicate of docs-architect)
- `reference-builder` (absorbed into docs-architect)
- `sql-pro`, `sql-query-engineer`, `database-optimizer` (merged into database)
- `refactorer`, `refactor-planner`, `tech-debt-resolver`, `modernizer` (merged into refactoring)
- `investigator` (absorbed into debugger)
- `porter` (absorbed into migrator)
- `sales-automator` (outside code agent scope)
- `reflector` (overlaps general reasoning)
- `meta-programming-pro` (niche, absorbed into language-specific agents)

**Enhanced:**

- All surviving agent descriptions updated with cross-references and PROACTIVELY trigger conditions
- Fixed analyzer.md registration gap (file existed but was not registered in plugin.json)

### Fixed

- `analyzer` agent now registered in plugin.json (was missing since v1.0.0)

## [1.0.0] - 2025-11-17

### Added

**Consolidated Repository Structure**

- Single repository serves as both plugin and marketplace
- Marketplace manifest included in `.claude-plugin/marketplace.json`
- Simplified installation: add repository once, access all features
- No separate marketplace repository needed

#### Agents (57 total)

**Language Specialists (16)**

- rust-pro - Rust Edition 2024 with ownership, lifetimes, zero-cost abstractions
- rust-pro-ultimate - Grandmaster-level Rust for complex scenarios
- typescript-pro - Strict TypeScript with discriminated unions, no any/unknown
- python-pro - Modern Python with type hints, asyncio, dataclasses
- golang-pro - Idiomatic Go with context-first APIs, goroutines
- java-pro - Java 21+ with records, virtual threads, sealed classes
- kotlin-pro - Kotlin K2 with coroutines, null safety, immutability
- cpp-pro - Modern C++20+ with RAII, smart pointers, ranges
- cpp-pro-ultimate - Grandmaster-level C++ with template metaprogramming
- c-pro - Modern C with memory safety, systems programming
- c-pro-ultimate - Master-level C for kernel programming, extreme optimization
- javascript-pro - ES6+ with async patterns, Node.js APIs
- php-pro - Modern PHP with generators, SPL structures
- csharp-pro - Modern C# with async/await, LINQ, .NET 6+
- sql-pro - Complex SQL queries, optimization, schema design
- sql-query-engineer - BigQuery, data analysis, and insights

**Architecture & Design (7)**

- architect - System architecture, scalability, technical decisions
- backend-architect - Backend systems, APIs, database design
- graphql-architect - GraphQL schemas, resolvers, federation
- docs-architect - Technical documentation, architecture guides
- ui-ux-designer - Interface design, user experience, design systems
- artistic-designer - Visual design, aesthetics, beautiful interfaces
- branding-specialist - Brand identity, visual language, corporate identity

**Code Quality (10)**

- code-reviewer - Expert code review, quality, security, maintainability
- debugger - Root cause analysis, error resolution, debugging workflows
- refactorer - Code restructuring, design improvements
- refactor-planner - Strategic refactoring plans, technical debt reduction
- test-writer - Test suites, TDD workflows
- test-designer-advanced - Edge cases, chaos engineering, property-based testing
- modernizer - Legacy code updates, modern practices adoption
- investigator - Deep debugging, root cause analysis
- criticizer - Critical analysis, constructive feedback
- reflector - Deep reflection, retrospectives, continuous improvement

**Performance (4)**

- performance - Whole-system performance optimization, profiling, benchmarking
- concurrency-expert - Thread safety, synchronization, parallel patterns
- memory-expert - Memory optimization, leak detection, allocation analysis
- database-optimizer - Query optimization, indexing, schema efficiency

**Specialized (13)**

- ml-engineer - ML pipelines, model serving, feature engineering
- mlops-engineer - ML infrastructure, experiment tracking, model registries
- data-engineer - ETL pipelines, data warehouses, streaming architectures
- quant-researcher - Financial models, trading strategies, market analysis
- trading-system-architect - HFT systems, market making, order execution
- security-auditor - Vulnerability review, OWASP compliance, secure auth
- migrator - System migrations, schema changes, version upgrades
- porter - Cross-platform code porting, language transitions
- docs - Technical documentation from codebases
- reference-builder - Exhaustive technical references, API docs
- meta-programming-pro - Code generation, DSLs, abstractions
- prompt-engineer - LLM prompts optimization, AI features
- sales-automator - Sales outreach, proposal templates, pricing pages

**Frontend & Mobile (4)**

- react-specialist - React components, hooks, state management
- flutter-specialist - Flutter widgets, state management, platform channels
- ios-developer - Swift/SwiftUI, UIKit, Core Data, App Store optimization
- mobile-developer - React Native/Flutter, offline sync, push notifications

**Infrastructure (2)**

- terraform-specialist - IaC best practices, modules, state management
- analyzer - Deep analysis, pattern recognition, codebase insights

**Maintenance (1)**

- tech-debt-resolver - Technical debt identification and strategic resolution

#### Commands (127 total)

**Analysis (12 commands)**

- analyze/code/elaborate - Deep code elaboration and explanation
- analyze/code/map - Map codebase architecture and structure
- analyze/code/schema - Extract and document data schemas
- analyze/data/data-flow - Analyze data flow patterns
- analyze/data/data-viz - Create data visualizations
- analyze/data/visualize - Generate visual representations
- analyze/db/db-optimize - Database optimization recommendations
- analyze/research/deep-dive - Research with web sources
- analyze/research/deep-web-research - Extensive web research with citations
- analyze/research/investigate - Investigative analysis of complex topics
- analyze/research/quick-web-research - Fast web research
- analyze/think/think - Structured thinking with sequential analysis

**Code (14 commands)**

- code/analyze/analyze-deps - Dependency analysis
- code/analyze/bottleneck - Identify performance bottlenecks
- code/analyze/dependencies - Dependency graph analysis
- code/analyze/deps - Quick dependency check
- code/analyze/technical-debt - Technical debt assessment
- code/fix/bug-fix - Systematic bug fixing workflow
- code/generate/api - Generate API implementations
- code/migrate/deno-ify - Migrate code to Deno
- code/migrate/migrate - General migration workflows
- code/navigate/related - Navigate to related files intelligently
- code/refactor/refactor - Code refactoring workflow
- code/refactor/simplify - Simplify complex code
- code/refactor/standardize - Standardize code patterns

**Context (25 commands)**

- Context loaders for Dragonfly, PostgreSQL, RedPanda, ScyllaDB
- Deno Fresh and Deno scripting contexts
- Go concurrency, ConnectRPC, and web contexts
- Java Quarkus, Spring, and Temporal contexts
- Kubernetes (Cilium, Flux, K8s, Talos) contexts
- Observability and logging contexts
- Project auto-detection context
- Rust async, database, and web contexts
- Security context
- Testing contexts for Deno, Go, Java, and Rust
- Web contexts (Fresh, GitHub CLI, GitHub Actions, Tailwind, Temporal, etc.)

**Documentation (8 commands)**

- docs/analyze/explain - Explain code and documentation
- docs/generate/api-docs - Generate API documentation
- docs/generate/changelog - Generate changelog from commits
- docs/generate/document - Generate full documentation
- docs/generate/onboard - Create onboarding documentation
- docs/manage/docs-add - Add new documentation sections
- docs/manage/docs-init - Initialize documentation structure
- docs/manage/docs-update - Update existing documentation

**Git (6 commands)**

- git/commit/commit - Create atomic commits with Conventional Commits
- git/commit/commit-push - Commit and push to remote
- git/pr/pr-check - Check PR status and CI/CD state
- git/pr/pr-create - Create PR with intelligent analysis
- git/pr/pr-review - Review and manage PRs
- git/pr/pr-update - Update existing PRs
- git/review/review-git - Git history review

**Meta (10 commands)**

- meta/command/generate-command - Generate new slash commands
- meta/command/ideate-commands - Brainstorm command ideas
- meta/extract/knowledge-extract - Extract knowledge from codebases
- meta/ideate/ideate-new - Ideate new features and approaches
- meta/reflect/reflection - Deep reflection on decisions and outcomes
- meta/search/search-smart - Intelligent codebase search
- meta/util/scratch - Scratch pad for quick notes
- meta/util/translate - Translate content between languages

**Scaffolding (8 commands)**

- scaffold/deno/scaffold-deno-fresh - Scaffold Deno Fresh app
- scaffold/deno/scaffold-deno-script - Scaffold Deno script
- scaffold/go/scaffold-go-connect - Scaffold Go Connect RPC service
- scaffold/go/scaffold-go-http-server - Scaffold Go HTTP server
- scaffold/java/scaffold-java-quarkus - Scaffold Quarkus application
- scaffold/rust/scaffold-rust-axum - Scaffold Axum web service
- scaffold/rust/scaffold-rust-cli - Scaffold Rust CLI application

**Security (4 commands)**

- security/audit/audit - Security audit
- security/audit/secrets-audit - Scan for exposed secrets
- security/model/harden - Security hardening recommendations
- security/model/threat-model - Generate threat models (STRIDE methodology)

**Task Management (9 commands)**

- task/manage/add-code-reviews-to-task - Add code reviews to tasks
- task/manage/task-archive - Archive completed tasks
- task/manage/task-create - Create new tasks
- task/manage/task-list - List all tasks
- task/manage/task-log - Log task activities
- task/manage/task-search - Search through tasks
- task/manage/task-show - Show task details
- task/manage/task-update - Update existing tasks
- task/view/task - View task information

**Testing (10 commands)**

- test/analyze/coverage - Test coverage analysis
- test/fix/flaky-fix - Fix flaky tests
- test/generate/integration-test - Generate integration tests
- test/generate/test-gen - Generate test suites
- test/run/load-test - Load testing
- test/run/tdd - Test-driven development workflow
- test/run/validate - Validation with auto-detection

**Tools (5 commands)**

- tool/cpr - Code, PR, and review workflows
- tool/diagram - Generate diagrams (nomnoml/mermaid)
- tool/five - Five-question analysis framework
- tool/review - Code review
- tool/zed-task - Zed editor task integration

**Workflow (17 commands)**

- workflow/create/epic - Create epic with sub-tasks
- workflow/create/prototype - Rapid prototyping workflow
- workflow/manage/clean - Clean up temporary files and artifacts
- workflow/manage/integrate - Integration workflows
- workflow/manage/organize - Organize project structure
- workflow/manage/plan - Strategic planning
- workflow/manage/release - Release management
- workflow/manage/sync - Synchronization workflows
- workflow/start/start - Start new project/feature workflow
- workflow/view/next-steps - Suggest next steps
- workflow/view/options - View available options
- workflow/view/progress - Show progress
- workflow/view/summary - Generate summary
- workflow/view/tldr - Quick summary

#### Core Features

**Diagram-First Engineering**

- Five mandatory diagrams: Architecture, Data Flow, Concurrency, Memory, Optimization
- Nomnoml for conversations, Mermaid for documentation
- Non-negotiable requirement for non-trivial implementations

**Surgical Editing Workflow**

- Find → Copy → Paste pattern
- AST-based transformations with ast-grep (highly preferred)
- Minimal context extraction with precise targeting
- Preview → Validate → Apply workflow

**Atomic Commit Protocol**

- Conventional Commits v1.0.0 compliance
- Type-classified commits (feat, fix, build, chore, ci, docs, perf, refactor, style, test)
- One logical change per commit
- Independent testability and reversibility

**Confidence-Driven Execution**

- Adaptive behavior based on familiarity, complexity, risk, and scope
- Four confidence levels with distinct patterns
- Automatic confidence calibration based on outcomes

**Tool Selection Mandate**

- ast-grep (HIGHLY PREFERRED) for code operations
- native-patch for file edits
- ripgrep for text/comments/strings
- fd for file discovery (NEVER find)
- eza for directory listing (NEVER ls)
- Banned: sed for edits, find, ls, grep for code patterns

#### Configuration

**settings.json**

- Full tool permissions (ast-grep, fd, rg, cargo, npm, git, etc.)
- MCP integration (time, browser, git, context7, tavily, etc.)
- Security denials (sed -i, force push, destructive commands)
- Hooks for event-driven automation
- Bypass permissions mode by default
- Always thinking enabled

**CLAUDE.md**

- ODIN methodology and principles
- Language-specific guidelines (Rust 2024, TypeScript, Python, Go, Java, Kotlin, C++, C, JavaScript, PHP, C#, SQL)
- UI/UX design guidelines
- Verification and refinement patterns
- Decision heuristics and frameworks

#### Documentation

- Full README with installation, usage, and methodology
- CHANGELOG for version tracking
- Plugin manifest with full registry
- Marketplace structure for distribution

### Philosophy

**Core Principles**

1. Investigate Before Acting - Never speculate about unread code
2. Diagram-First Design - Five diagrams mandatory before implementation
3. Surgical Precision - Minimal, targeted changes using AST-based tools
4. Atomic Commits - One logical change per commit, properly typed
5. Confidence-Driven - Adapt behavior based on familiarity and risk
6. Tool Selection - ast-grep > native-patch > ripgrep

**Quality Standards**

- Functional accuracy ≥ 95%
- Code quality ≥ 90%
- Design excellence ≥ 95%
- Performance within budgets
- Error recovery 100%
- Security compliance 100%

[1.0.0]: https://github.com/OutlineDriven/odin-claude-plugin/releases/tag/v1.0.0
