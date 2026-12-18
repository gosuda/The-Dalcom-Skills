---
name: dstack-guide
description: 'Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. Recommends one route and runs none of it. Not for a repository orientation or first contribution: use onboard. Not for proving that no skill covers a job: use retro.'
---

# DStack Guide

Recommend exactly one route; run none of it. Plugin references are shortlists. Before recommending a skill, read its SKILL.md and any required references. The skill's SKILL.md defines prerequisites, authority, completion checks, and stopping conditions. If a conflict remains unresolved, do not recommend that route.

## Answer in five steps

1. Restate the situation in one sentence. Choose one area: main flow, an on-ramp, a stance, codebase health, writing, skill maintenance, or session care. For another plugin, read its reference under Other plugins first.
2. If two routes fit equally, ask the one question that separates them, such as "Do you have an approved plan?" or "Is the cause known?". Wait for the answer before giving a route. Never list every option.
3. Give exactly one route. If none fits, recommend `/skill:retro` in skill-gap mode to name the owner or document the gap. Give a pasteable command for each step. Say why each step comes next. Combine compatible skills in one command when they fit one pass, for example `/skill:autopilot /skill:askme` or `/skill:autopilot /skill:parallel-launch`. Name prerequisites. Name the check that proves the route complete. Compounded skills keep their approval gates.
4. Add a stance from Stances only in two cases: the user names a pressure such as less code, replace instead of patch, correctness by construction, or evidence before claims; or the step would otherwise bloat, patch around a problem, or assert without proof. Stack it in the same message as the step it shapes. Otherwise leave Stances out.
5. Recommend the route and stop: run no step, install no plugin, dispatch no worker. A match or invocation grants no remote writes, including all watch repairs. The user must request each remote write and approve its exact action, target, and content before it is sent. Commits require authorization.

Use `/skill:<slug>` in omp or if the host syntax is unknown. In Claude Code and Devin, include the plugin, for example `/dstack-core:<slug>` or `/dstack-git:worktree`. Codex uses `$<slug>`. Cursor and Antigravity use `/<slug>` picked by name. Hermes Agent uses `<plugin>:<slug>`. For Grok, Kimi, and other hosts, use the documented form when known. If a plugin is missing, Claude Code uses `claude plugin install <plugin>@dstack`. Codex uses `codex plugin add <plugin>@dstack`. Give no install command for other hosts. Mark each skill that disables model invocation as `(user only)`. Name it for the user to invoke. Never dispatch it.

For independent work, `orchestrate`, `fan out`, and `workflowz` point to `/skill:parallel-launch`. An ordered plan points to `/skill:subagent-driven`, the ordered plan controller. At the next dispatch, `orchestrate more` or `more workflowz` asks for more ready work with disjoint writes. `orchestrate max` asks for all such work within host and provider limits. Inside a running `/skill:autopilot` chain, `orchestrate` and `workflowz` resume that chain. They grant no approval and start no new plan. `continue`, `go`, and `do it now` resume the chain the same way.

## The main flow: from request to shipped change

1. Ground the stack when versions or libraries matter. `/skill:ground-latest` chooses the current stable or LTS version before code is written. `/skill:research` covers a named library's documentation. `/skill:source-driven` ties framework code to that documentation while writing.
2. Clarify in plan mode. `/skill:askme` interviews until scope, referents, and acceptance criteria are settled. `/skill:exhaustive` checks coverage of a state, decision, requirement, or behavior space against a second enumeration. `/skill:architect` designs a non-trivial unit or finds a codebase's weakest module. `/skill:clarify` lists ambiguity in a written request. `/skill:decide` resolves a fork and applies the choice. `/skill:autodecide` settles routine choices under your directives, with approval gates intact. `/skill:generalize` states the rule implied by a set of examples.
3. Plan. `/skill:plans` writes a plan that keeps every outcome and constraint. `/skill:autoplan` reviews a plan or idea from four perspectives. It then requires an independent verdict on the exact plan. Standalone, it stops for human approval. Paired with `/skill:autopilot`, it hands off only if execution was requested and required approvals are in place. `/skill:spec-driven` covers unclear requirements or a change that crosses modules. `/skill:wayfinder` covers work that cannot fit one session. Chart it as decision tickets first.
4. Turn the approved plan into tasks. `/skill:todos-update` resyncs the task list with the plan and the tree. `/skill:todos-enhance` sharpens tasks that read as headings. `/skill:todo-add` records one new requirement in the task list and its durable source only when the message contains a `TODO ADD:` line with a requirement.
5. Execute ordered work from the approved plan or its tasks.
   - `/skill:autopilot` runs execute, simplify, review, finalize, and report under gates. It starts after plan-mode approval, a written approval such as approved, approve all, run it, or go on following the plan, a plan subject in the invocation, or a request where every item names a location and the expected change. `mode:stack` covers dependent local layers and authorized local commits. Stop at verified handoff. Do not merge. A local plan stack is not a GitHub PR Stack and grants no publication or merge approval.
   - With only an idea and no plan, use `/skill:autopilot` with `mode:idea`. It reviews the idea from four perspectives. It presents the amended plan. It then runs the same gates. Approval covers local, reversible work only. Remote writes still need their own request and approval.
   - `/skill:subagent-driven` dispatches an ordered plan's tasks in sequence. `/skill:parallel-launch` covers independent pieces, phased audits, migrations, and sweeps one context cannot hold. Stack it with `/skill:subagent-driven` when the plan includes independent tasks. Only tasks with disjoint writes can run together.
   - `/skill:do-it-now` finishes all authorized work. It waives no approval and no failed gate.
6. Clean only what the request covers. `/skill:purge-slop-docs` cleans stale prose. `/skill:tests-purge-unneeded` handles a test audit, with proof before removal. `/skill:simplify` makes code simpler with unchanged behavior. After a behavior change, `/skill:sync-docs` reports drift by default. Apply mode can correct a verified version or add a missing changelog entry. It does not rewrite a contract.
7. Verify and ship. `/skill:plans-complete` checks the implementation against the plan. `/skill:verification-before-completion` checks each claim against current evidence. `/skill:reviews` covers one diff, branch, PR, or MR: `standard` for one pass, `depth` for three parallel passes. `/skill:commit` makes local atomic commits. `/skill:commit-push-pr` covers a feature branch and its PR or MR, including review evidence. In `no-pull-request` mode, `/skill:commit-push-pr` covers the approved feature branch from detached HEAD or the default branch when no PR was requested. Publishing requires a verified remote and base branch. Never push to a default or protected ref, force-push, or rewrite published history. For a checked-out, verified non-default and unprotected branch without a PR, name dstack-git's `/skill:commit-push-current` (user only). `/skill:autowatch` covers end-to-end delivery or a watch on one change, a named set, all open changes, or Main CI. In `continuous` mode, a clean check does not end the watch.
8. Close the loop. `/skill:retro` looks back on a finished session or cycle with evidence. It repairs skills, instructions, and setup the evidence confirms as a cause of friction. If it finds a lesson worth keeping, `/skill:compound` captures the generalized invariant from a verified fix or closed session. It can also refresh existing solution docs.

### At a phase boundary

A phase ends when you think "that part is done". Decide what happens to the context there, never in the middle of a phase.

- Continue in the same session when the next phase needs this one's reasoning word for word, such as going from planning to execution.
- Delegate a tightly scoped piece with `/skill:subagent-driven` or `/skill:parallel-launch` when it can run without you.
- Use `/skill:handoff` only when the work travels: to another harness, another directory, or a colleague.
- In a fresh session after a break, `/skill:catchup` explains what happened while you were away, or recovers prior session work and its current status.
- When the user asks what changed since their last message and needs plain words plus action items they can decide from the reply alone, `/skill:recap-chat-changes` catches them up in the current chat.

## On-ramps

Situations that create work and then join the main flow.

- Something broke. `/skill:fix` handles a known local cause, such as a failing verifier, a compiler error, a traceback, or a pasted `FIX:` block. It routes root repair through `/skill:grill-core`. `/skill:grill-core` handles an unknown failure or recurring fault class directly. `/skill:ci-fix` handles CI checks only when CI is red. Its modes are `fix`, read-only `classify`, and bounded `sweep` on a PR, branch, or Main CI. Let sweep mode or `/skill:autowatch` keep watching. Do not invoke it again by hand.
- Review feedback arrived. `/skill:resolve-pr-comments` handles GitHub PR or GitLab MR review threads, top-level comments, review bodies, and comment URLs. `/skill:resolve` handles local review in `analyze` or `reception` mode, audit-tool report batches, and mode-driven PR/MR triage in `summary`, `interactive`, or `autonomous` mode. Both handle one target or `parallel:open` or `parallel:merged` follow-up PRs in one pass through `/skill:grill-core`. `/skill:review-fix-loop` handles repeated repair batches without a watch. It schedules work and checks convergence. dstack-git's `/skill:watch-and-repair-pr` handles one PR or MR cycle. `/skill:autowatch` handles a continuing watch. `/skill:resolve-merge-conflicts` handles stopped git merge, rebase, cherry-pick, or stash-pop conflicts.
- GitHub stacked PRs. `stacked PRs`, `PR Stack N`, `stack:N`, and native `https://github.com/OWNER/REPO/stack/N` URLs (docs checked 2026-12-18) count only when the user asks for the stack itself, in the verified repo. Stack `N` is not PR `N`. Recognition alone authorizes no action. Route by job: one review across all members to `/skill:parallel-review`, one PR to `/skill:reviews`, one feedback sweep to `/skill:resolve-pr-comments`, repeated repair and recheck to `/skill:review-fix-loop`, an ongoing watch to `/skill:autowatch`, publication to `/skill:commit-push-pr`, an explicit split to dstack-git's `/skill:atomic-issues-prs`, an explicit landing to dstack-git's `/skill:gate-and-merge` (user only), and a local dependent plan to `/skill:autopilot` with `mode:stack`.
- Merge queues, trains, and native stack landing. Inspection is read-only: route review, watch, and repair as above, changing no queue or train membership. Maintenance is that repair work, never landing. Actual landing goes only to dstack-git's `/skill:gate-and-merge` (user only), explicitly user-invoked, with separate human approval per enqueue, dequeue, auto-merge enable, or merge, and read-back after each. Plain auto-merge is not queue membership, and a queue or train entry does not prove merged ([GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [GitHub stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), [GitHub async merge](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously), [GitLab merge trains API](https://docs.gitlab.com/api/merge_trains/), [GitLab merge trains](https://docs.gitlab.com/ci/pipelines/merge_trains/), [`git merge-tree`](https://git-scm.com/docs/git-merge-tree), docs checked 2026-12-18).
- `/skill:audit-project` with `--quick` audits a single bug without repairs. `/skill:security-review` handles security assessments.
- `/skill:explore` maps a repository new to you or the agent. `/skill:inits` records its costly conventions in AGENTS.md. `/skill:setup-repo` adds gitignore rules, hooks, and review rules. `/skill:strict-validation-setup` sets up strict gates.
- `/skill:breaking-driven` with `/skill:refactor-break-compat` handles rebuilding or porting a codebase. `/skill:wayfinder` then handles a rebuild that cannot fit one session. `/skill:fromzero` replaces an attempt from a clean pad. That attempt needs a commit first.
- `/skill:ground-latest` with `/skill:deps-upgrade` handles a dependency or version problem.
- `/skill:reduce-ci-time` handles one bottleneck in pipeline time and capacity. `/skill:reduce-compile-time` handles one in builds. `/skill:reduce-testing-time` handles one in tests. `/skill:autowatch` checks eight gates in parallel on the pinned revision for a full watch when the request names `autoresolve`, `full loop`, `all gates`, `slow ci`, `slow build`, `slow tests`, or `drift`.
- `/skill:plan-review` gives a read-only plan verdict before execution. `/skill:parallel-review` gives independent per-target review of every issue, PR, or MR in named repositories or filters. Review drafts without changing their status. Keep clean or incomplete results local.
- `/skill:autospecfeedback` pauses only dependent work when evidence disproves an approved premise. During a watch or finalization, `/skill:autoparity` identifies the source of each changed copy. Regenerate derived files. Never rewrite a promise to fit faulty code.

## Stances

A stance changes how a step is done, not what it does. Stack it in the same message as the step it shapes. For example, use `/skill:architect /skill:abstract-well` or `/skill:minimalism-driven /skill:breaking-driven`. Compound compatible workflow skills on one line. For example, use `/skill:autopilot /skill:askme` or `/skill:reviews /skill:security-review`.

| Stance | Skills |
|---|---|
| Less code | `/skill:minimalism-driven`, `/skill:necessary-work`, `/skill:no-comments` |
| Replace instead of patch | `/skill:offensive-driven`, `/skill:breaking-driven` with `/skill:refactor-break-compat`, `/skill:fromzero`, `/skill:to-greenfield` |
| Rebuild from primitives | `/skill:from-first-principle` |
| Correct by construction | `/skill:type-driven`, `/skill:contract-driven`, `/skill:proof-driven`, `/skill:validation-first-driven`, `/skill:constraint-driven` |
| Tests | `/skill:tests-practices`, `/skill:tests-adversarial`, `/skill:exhaustive` |
| Evidence before claims | `/skill:no-excuses`, `/skill:doubt-driven`, `/skill:source-driven` |
| Abstraction shape | `/skill:tasty-abstraction`, `/skill:abstract-well`, `/skill:complexity-grill` |

## Codebase health

`/skill:simplify` handles behavior-preserving changes inside a module. Its `autodecomplexify` mode ranks causes of complexity across a repository. `/skill:codebase-design` removes unnecessary structure. `/skill:architect` handles module boundaries. `/skill:abstract-well` classifies wrappers in chat.

`/skill:architecture-simplification` handles explicitly requested layout changes. `/skill:organize-directories` handles moves that preserve history. `/skill:guillotine` handles residue across code, docs, tests, and config. `/skill:refactor-break-compat` removes a consumer-facing surface.

`/skill:docs-practices` decides if a durable record is needed. It extracts contracts or ADRs. It checks them against code in both directions. `/skill:sloplint` reports code-quality findings. It repairs them only when authorized. `/skill:reduce-testing-time` handles repeated verification of unchanged work with `select-only`. It chooses checks without editing files or dropping tests.

## Writing and visuals

`/skill:unslop` removes AI tells from prose. `/skill:writing-for-agents` shapes AGENTS.md files and other documents agents read. `/skill:show-me` turns an explanation into a table, chart, diagram, or mockup. `/skill:brainstorm` refines supplied material. `/skill:ideate-multiple-agents` generates several independent candidates.

## Skills themselves

For one task, `/skill:retro` in skill-gap mode names the owner or gives a missing-skill brief and stops. The check makes no edits and never invokes the matched skill or directs the user to it. Across sessions, retro looks for repeated workflows and preferences and checks how skills performed. It makes evidence-backed improvements on explicit request or after a session-wide gap check, unless the user specifies `report-only`. For a request to create or update a skill, `/skill:writing-for-agents` shapes the skill directory and its SKILL.md. Before installing or shipping a skill, use `/skill:skill-scanner` for a security audit. Deduplication, model retuning, and marketplace review live in dstack-skills.

## Session care

In dstack-run, `/skill:enforce-workflow-constraints` (user only) holds a bounded workflow to its boundaries. In dstack-planning, `/skill:let-fate-decide` (user only) picks among valid options when the user delegates the choice.

## Other plugins

Each plugin outside dstack-core has a reference beside this file. Read the one whose domain the situation names; its routes name every skill in that plugin.

| Reference | Read it when the situation involves |
|---|---|
| `references/dstack-planning.md` | framing a vague product idea, comparing options or viewpoints, a second opinion on a decision, an overbuilt plan that needs cutting, state machines, goal-state contracts, 3D direction workflows, sharpening a task or prompt with domain practices |
| `references/dstack-code.md` | writing or reviewing code in a named language or framework, structural search and rewrite, unit mixing, a question about one symbol or file, agent-friendly CLIs |
| `references/dstack-review.md` | visual or per-finding review walkthroughs, one PR versus a whole GitHub PR Stack, adversarial interrogation, concealment patterns |
| `references/dstack-testing.md` | end-to-end journeys, exploratory sessions, chaos, load, simulation, metamorphic and differential testing, agent evals, browser or Electron testing, CLI and TUI verification, smoke tests, TLA+ specs, reusable formal verification skills, verification loops that repeat, native desktop windows and repeatable PTY checks |
| `references/dstack-git.md` | publishing a feature branch, maintaining a repository backlog, atomic pull request series and GitHub PR Stacks, worktrees, stacked commits, gating and merging pull request queues, issue triage |
| `references/dstack-run.md` | splitting work across subagents, tasks that must run in order, sizing a run, watching a target, a loop that misbehaves, steps only a human can take, a long autonomous run |
| `references/dstack-infra.md` | CI/CD pipelines, releasing and deploying changes, deployment configuration, observability, cross-service trace forensics, Terraform HCL validation, local shell and `just` gates, workflow capacity |
| `references/dstack-security.md` | security findings and triage, CodeQL, fuzzing campaigns and harnesses, smart contracts, supply chain, crypto and zeroization audits |
| `references/dstack-research.md` | sourced research reports, drift between docs and code, GitHub solution search, how a code path works, why code or a design choice works a certain way |
| `references/dstack-knowledge.md` | saving and cleaning memory files, syncing after a gap, weekly reviews, summarizing past work |
| `references/dstack-learn.md` | learning a concept, onboarding to a repository, courses and capstones, restating an unclear answer, reframing work with expert terms and analogies |
| `references/dstack-skills.md` | deduplicating skills or shared doctrine, retuning skills for a new model, marketplace review, a personal taste skill |
| `references/dstack-writing.md` | documentation, READMEs, copywriting, plain-language and STE rewrites in English, Korean, or French |
| `references/dstack-design.md` | UI design systems, prototypes, frontend fidelity, animation, visual benchmarks |
| `references/dstack-typescript.md` | TypeScript types, Node.js services, graceful shutdown, Node internals |
| `references/dstack-native.md` | C, C++, assembly, ABI, linking, ELF, GDB, sanitizers, kernels, Go, Zig cross-builds, reverse engineering, live process forensics |
| `references/dstack-rust.md` | Cargo, idiomatic Rust, async internals, FFI, unsafe, cross-compilation, Rust debugging and build times |
| `references/dstack-performance.md` | measured optimization, hot paths, heap profiling, SIMD, CPU kernels, a first screen that ships too many bytes, vetting benchmark claims, allocation and concurrency design |
| `references/dstack-marketing.md` | developer marketing, launches, communities, content, search, competitive research |
