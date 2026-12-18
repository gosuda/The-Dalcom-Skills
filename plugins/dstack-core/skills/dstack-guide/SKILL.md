---
name: dstack-guide
description: 'Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. Recommends one route and runs none of it. Not for a repository orientation or first contribution: use onboard. Not for proving that no skill covers a job: use retro.'
---

# DStack Guide

Recommend exactly one route and run none of it. Plugin references are shortlists. Before recommending a skill, read its `SKILL.md` and any required references. The skill's `SKILL.md` defines prerequisites, authority, completion checks, and stopping conditions. If a conflict remains unresolved, do not recommend that route.

## Answer in five steps

1. Restate the situation in one sentence. Choose one area: main flow, an on-ramp, a stance, codebase health, writing, skill maintenance, or session care. For another plugin, read its reference under Other plugins first.
2. If two routes fit equally, ask the one question that separates them, such as "Do you have an approved plan?" or "Is the cause known?". Wait for the answer before giving a route. Never list every option.
3. Give exactly one route. If none fits, recommend `/skill:retro` in skill-gap mode to name the owner or document the gap. Give a pasteable command for each step. Say why each step comes next. Combine compatible skills in one command when they fit one pass, for example `/skill:autoshot /skill:askme` or `/skill:autoshot /skill:fan-out`. Name prerequisites and the check that proves the route complete. Compounded skills keep their approval gates.
4. Add a stance from Stances only when the user names a pressure (less code, replace instead of patch, correctness by construction, evidence before claims) or when the step would otherwise bloat, patch around a problem, or assert without proof. Stack it in the same message as the step it shapes. Otherwise leave Stances out.
5. Recommend the route and stop: run no step, install no plugin, dispatch no worker. A match or invocation grants no remote writes, including all watch repairs. The user must request each remote write and approve its exact action, target, and content before it is sent. Commits require authorization.

Use `/skill:<slug>` in omp or if the host syntax is unknown. In Claude Code and Devin, include the plugin, for example `/dstack-core:<slug>` or `/dstack-git:worktree`. Codex uses `$<slug>`. Cursor and Antigravity use `/<slug>` picked by name. Hermes Agent uses `<plugin>:<slug>`. For Grok, Kimi, and other hosts, use the documented form when known. If a plugin is missing, Claude Code uses `claude plugin install <plugin>@dstack` and Codex uses `codex plugin add <plugin>@dstack`; give no install command for other hosts. Mark each skill that disables model invocation as `(user only)`, name it for the user to invoke, and never dispatch it.

For independent work, coupling-based orchestration, role panels, `orchestrate`, `fan out`, and `workflowz` point to `/skill:fan-out`. An ordered plan points to `/skill:subagent-driven`. At the next dispatch, `orchestrate more` or `more workflowz` asks for more ready work with disjoint writes, and `orchestrate max` asks for all such work within host and provider limits. Inside a running `/skill:autoshot` chain, `orchestrate`, `workflowz`, `continue`, `go`, and `do it now` resume that chain, grant no approval, and start no new plan.

## The main flow: from request to shipped change

1. Ground the stack when versions or libraries matter. `/skill:ground-latest` enumerates every stack and tool behind new or materially changed claims (examples, commands, and references included) and grounds current stable or LTS versions before writing. `/skill:research` covers a named library's documentation. `/skill:source-driven` ties framework code to that documentation while writing.
2. Clarify in plan mode. `/skill:askme` interviews until scope, referents, and acceptance criteria are settled. `/skill:exhaustive` checks coverage of a state, decision, requirement, or behavior space against a second enumeration. `/skill:architect` designs a non-trivial unit or finds a codebase's weakest module. `/skill:clarify` lists ambiguity in a written request. `/skill:decide` resolves a fork and applies the choice. `/skill:autodecide` settles routine choices under your directives, with approval gates intact. `/skill:generalize` states the rule implied by a set of examples.
3. Plan. `/skill:plans` writes a plan that keeps every outcome and constraint. `/skill:autoplan` reviews a plan or idea from four perspectives, separates mechanical choices, reversible taste, and changed premises in its register, and requires an independent verdict on the exact plan bytes. Standalone, it stops with one host-appropriate offer line. Paired with `/skill:autoshot`, it hands off an explicit implementation request with the quoted plan path, verified `artifact_sha256`, and approval evidence (never a bare path alone, which stays read-only) only when execution was explicitly requested, required plan approvals hold, and the file digest matches `artifact_sha256`. `/skill:spec-driven` covers unclear requirements or a change that crosses modules. `/skill:wayfinder` charts work that cannot fit one session as decision tickets first.
4. Manage tasks. `/skill:todos-update` owns all three explicit task operations: literal `TODO ADD:` adds one requirement native-first plus durable record with partial-failure replay (replay branches before native append when a verified native-only item carries `requirement-source-write-failed` after a failed durable write, whereas a failed native append with neither record takes the normal add path), explicit refinement splits vague pending items with one acceptance criterion each without inferring completion, and resync reconciles the task list with the plan and tree and names one next action. Conflicting operations stop before writes.
5. Execute ordered work.
   - `/skill:autoshot` is the delivery owner for bounded direct implementation, specified ready plans, and ordered contract layers (`mode:stack`). It requires explicit implementation intent: a plan path alone or advice cannot write. Unformed ideas, cross-module specs, or `requirements-only` artifacts route through four-perspective planning and required approvals before edits. `mode:stack` requires local commit authority and stops at verified handoff without merging; native `stack:N` is rejected under `mode:local`. Evidence mode follows Git-metadata presence independently of verifier discovery: Git-metadata workspaces use Git digests, and non-Git workspaces use an in-memory byte checkpoint. Project-native manifests or CI bind verifiers when present, even in non-Git archives; otherwise caller-supplied or acceptance-derived consumer checks bind in session memory, with no side files. `prove` separates red-to-green defect checks from green-to-green preservation checks and representative-fault guards while running every bound check on the final candidate. Its bundled references carry drift classification and disproved-premise handling. Review inheritance uses the full baseline test (newly reached defects in untouched code still block), and convergence keys by candidate tree OID (or non-Git byte digests), never patch ID.
   - `/skill:subagent-driven` dispatches an ordered plan's tasks in sequence and loads its synced `references/assumption-failure.md` when evidence disproves an approved premise. `/skill:fan-out` classifies coupling first (independent, ordered handoff, adversarial role panels), applying the fewer-than-two-concerns inline shortcut only to independent work so single-topic adversarial role panels still dispatch independent roles, and splits independent results before serializing shared state. Inline selections create no `.outline/fan-out/` ledger; dispatched routes (independent waves, ordered handoffs, adversarial role panels) create the run ledger only after selecting dispatch and before spawning the first worker. Stack it with `/skill:subagent-driven` when a plan has independent tasks with disjoint writes.
   - `/skill:do-it-now` finishes all authorized work without waiving approvals or failed gates.
6. Clean only what the request covers. `/skill:purge-slop-docs` cleans stale prose and maps anchors and inbound links before cuts (whole-file deletion needs file-specific approval). `/skill:tests-purge-unneeded` audits tests with proof before removal, checks dynamic/config/export reach, and treats mutation prefilters as leads rather than proof. `/skill:simplify` simplifies code with unchanged behavior and in `autodecomplexify` mode ranks repository-wide causes by distinct downstream consumers. `/skill:sync-docs` separates current truth, compatibility floors, and historical claims, binds checked examples to producer and revision, reports drift by default, and applies only safe version or changelog edits.
7. Verify and ship. `/skill:plans-complete` checks implementation against the plan without running pending checks. `/skill:verification-before-completion` verifies each claim against current evidence and checks workload, limiter, spread, and noise floor on supplied measurements without re-benchmarking. `/skill:reviews` covers one diff, branch, PR, or MR (`standard` or `depth`) and compares proved effects against the approved boundary after cold review to report collateral breaks. `/skill:commit` makes local atomic commits. `/skill:commit-push-pr` publishes a feature branch and PR or MR (`no-pull-request` pushes without a PR; never pushes to default or protected refs, force-pushes, or rewrites published history). For a checked-out verified unprotected non-default branch without a PR, name dstack-git's `/skill:commit-push-current` (user only). `/skill:autowatch` owns opt-in watches on one PR, a named set, all open changes, or Main CI: it requires a finite overall deadline before dispatch and loads its synced `references/drift.md` on drift or finalization.
8. Close the loop. `/skill:retro` mines session evidence to repair confirmed skill or setup friction. `/skill:compound` captures one generalized invariant from a verified fix or closed session, keeping durable records separate from reader guides.

### At a phase boundary

Decide what happens to context when a phase ends, never mid-phase.

- Continue in the same session when the next phase needs this one's reasoning verbatim, such as planning into execution.
- Delegate a tightly scoped piece with `/skill:subagent-driven` or `/skill:fan-out` when it can run without you.
- Use `/skill:handoff` only when work travels to another harness, directory, or colleague.
- In a fresh session after a break, `/skill:catchup` recovers prior session work and current status.
- When the user asks what changed since their last message and needs plain words plus decision items, use `/skill:recap-chat-changes`.

## On-ramps

Situations that create work and then join the main flow.

- Something broke. `/skill:grill-core` owns both known local repairs (failing verifier, compiler error, traceback, pasted `FIX:` block, already-adjudicated local repair; scoped local repair only with `verified`, `incomplete`, `unverified`, or `stopgap`) and unknown or recurring failures (diagnosis first). An explicit full-pipeline delivery request for that fix goes to `/skill:autoshot`. `/skill:ci-fix` handles red CI only (`fix`, read-only `classify`, or bounded `sweep`); let sweep or `/skill:autowatch` keep watching rather than re-invoking by hand.
- Work is stalled on a claimed blocker or dependency. `/skill:unblock` verifies live state, clears stale or local obstacles, isolates cycles, and narrows any genuine external or decision wall to one concrete unblocking action without bypassing approvals or gates (general code debugging belongs to `/skill:grill-core`, finishing unblocked work to `/skill:do-it-now`, and settling an unproved claim to `/skill:no-excuses`).
- Review feedback arrived. `/skill:resolve-pr-comments` handles GitHub PR or GitLab MR review threads, top-level comments, review bodies, and comment URLs. `/skill:resolve` handles local review (`analyze` or `reception`), audit-tool report batches, and mode-driven PR/MR triage (`summary`, `interactive`, `autonomous`). Both support single targets or `parallel:open` / `parallel:merged` follow-ups through `/skill:grill-core`. `/skill:review-fix-loop` schedules repeated repair batches without a watch, keys failed repairs by target, base, candidate tree OID, and normalized cause (never patch ID), and distinguishes prepared, uncertain, and confirmed send receipts. dstack-git's `/skill:watch-and-repair-pr` runs one PR/MR cycle, keying failed repairs by candidate tree OID (never patch ID). `/skill:autowatch` runs a deadline-bounded watch and passes its absolute expiry into `/skill:review-fix-loop` to cap all waits and stop before dispatch on expiry; both scheduler and delegated cycles key failed repairs by candidate tree OID (never patch ID). `/skill:resolve-merge-conflicts` resolves stopped git merge, rebase, cherry-pick, or stash-pop conflicts.
- GitHub stacked PRs. `stacked PRs`, `PR Stack N`, `stack:N`, and native `https://github.com/OWNER/REPO/stack/N` URLs (docs checked 2026-12-18) count only when the user asks for the stack itself in the verified repo. Stack `N` is not PR `N`. Recognition authorizes no action. Route by job: whole-stack review to `/skill:parallel-review`, one PR to `/skill:reviews`, one feedback sweep to `/skill:resolve-pr-comments`, repeated repair to `/skill:review-fix-loop`, a deadline-bounded watch to `/skill:autowatch`, publication to `/skill:commit-push-pr`, an explicit split to dstack-git's `/skill:atomic-issues-prs`, explicit landing to dstack-git's `/skill:gate-and-merge` (user only), and a local dependent plan to `/skill:autoshot` with `mode:stack`.
- Merge queues, trains, and native stack landing. Inspection is read-only; maintenance changes no membership. Only an explicitly user-invoked dstack-git `/skill:gate-and-merge` (user only), with separate human approval per enqueue, dequeue, auto-merge enable, or merge and read-back after each, may land. Plain auto-merge is not queue membership, and a queue or train entry does not prove merged ([GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [GitHub stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), [GitHub async merge](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously), [GitLab merge trains API](https://docs.gitlab.com/api/merge_trains/), [GitLab merge trains](https://docs.gitlab.com/ci/pipelines/merge_trains/), [`git merge-tree`](https://git-scm.com/docs/git-merge-tree), docs checked 2026-12-18).
- `/skill:audit-project` with `--quick` audits one bug without repairs. `/skill:security-review` handles security assessments.
- `/skill:explore` maps an unfamiliar repository. `/skill:inits` records costly conventions in `AGENTS.md` while keeping links and referenced commands valid. `/skill:setup-repo` adds gitignore rules, hooks, and review rules. `/skill:strict-validation-setup` sets up strict gates.
- `/skill:breaking-driven` with `/skill:refactor-break-compat` rebuilds or ports a codebase; `/skill:wayfinder` charts multi-session rebuilds; `/skill:fromzero` replaces a committed attempt from a clean pad.
- `/skill:ground-latest` with `/skill:deps-upgrade` settles dependency and version upgrades.
- `/skill:reduce-ci-time`, `/skill:reduce-compile-time`, and `/skill:reduce-testing-time` address one bottleneck each; `/skill:autowatch` checks eight gates in parallel on the pinned revision under a finite deadline when the request names `autoresolve`, `full loop`, `all gates`, `slow ci`, `slow build`, `slow tests`, or `drift`.
- `/skill:plan-review` gives a read-only plan verdict before execution. `/skill:parallel-review` reviews every issue, PR, or MR in named repositories or filters without changing draft status.

## Stances

A stance changes how a step is done, not what it does. Stack it in the same message as the step it shapes, for example `/skill:architect /skill:tasty-abstraction` or `/skill:minimalism-driven /skill:breaking-driven`. Compound compatible workflow skills on one line, for example `/skill:autoshot /skill:askme` or `/skill:reviews /skill:security-review`.

| Stance | Skills |
|---|---|
| Less code | `/skill:minimalism-driven`, `/skill:necessary-work`, `/skill:no-comments` |
| Replace instead of patch | `/skill:offensive-driven`, `/skill:breaking-driven` with `/skill:refactor-break-compat`, `/skill:fromzero`, `/skill:to-greenfield` |
| Rebuild from primitives | `/skill:from-first-principle` |
| Correct by construction | `/skill:type-driven`, `/skill:contract-driven`, `/skill:proof-driven`, `/skill:validation-first-driven`, `/skill:constraint-driven` |
| Tests | `/skill:tests-practices`, `/skill:tests-adversarial`, `/skill:exhaustive` |
| Evidence before claims | `/skill:no-excuses`, `/skill:doubt-driven`, `/skill:source-driven` |
| Abstraction shape | `/skill:tasty-abstraction`, `/skill:complexity-grill` |

## Codebase health

`/skill:simplify` simplifies module internals with unchanged behavior and in `autodecomplexify` mode ranks repository-wide causes by distinct downstream consumers. `/skill:codebase-design` makes cut-first codebase design decisions before adding structure. `/skill:architect` handles module boundaries, interfaces, and seams. `/skill:tasty-abstraction` both classifies supplied wrappers read-only (`useful`, `bad`, `busy`, `unclassified`, selecting one strongest winner) and designs one shallow boundary.

`/skill:architecture-simplification` executes explicitly approved layout changes. `/skill:organize-directories` moves directories while preserving history. `/skill:guillotine` removes residue across code, docs, tests, and config. `/skill:refactor-break-compat` removes a consumer-facing surface.

`/skill:docs-practices` decides whether a durable invariant record is needed (separate from reader guides), extracts contracts or ADRs, and checks them against code both ways. `/skill:no-comments` removes explanatory comments and verifies retained public docs after moving comments. `/skill:sloplint` reports code-quality findings and repairs only when authorized. `/skill:reduce-testing-time` with `select-only` chooses checks for repeated verification without editing files or dropping tests. `/skill:contract-driven` guards API boundaries and distinguishes HTTP protocol rules (RFC 9110 and RFC 9457) from application policy.

## Writing and visuals

`/skill:unslop` removes AI tells from prose while preserving glossary meaning, modals, negation, anchors, and prohibitions. `/skill:writing-for-agents` shapes agent-consumed documents and checks inbound links, triggers, and referenced commands when moving rules. `/skill:show-me` turns an explanation into a table, chart, diagram, or mockup. `/skill:brainstorm` refines supplied material. `/skill:ideate-multiple-agents` generates several independent candidates.

## Skills themselves

For one task, `/skill:retro` in skill-gap mode names the owner or gives a missing-skill brief and stops without invoking the match. Across sessions, retro improves skills and setup from evidence unless `report-only` is set. For authoring or editing a skill, use `/skill:writing-for-agents`. Before installing or shipping a skill, use `/skill:skill-scanner` for a security audit. Deduplication, model retuning, and marketplace review live in dstack-skills.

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
| `references/dstack-native.md` | C, C++, assembly, ABI, linking, ELF, GDB, sanitizers, kernels, Go, Zig cross-builds, reverse engineering, live process and call-level forensics |
| `references/dstack-rust.md` | Cargo, idiomatic Rust, async internals, FFI, unsafe, cross-compilation, Rust debugging and build times |
| `references/dstack-performance.md` | measured optimization, hot paths, heap profiling, SIMD, CPU kernels, a first screen that ships too many bytes, vetting benchmark claims, allocation and concurrency design |
