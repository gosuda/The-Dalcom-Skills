---
name: dstack-guide
description: 'Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. Recommends one route and runs none of it. Not for a repository orientation or first contribution: use onboard. Not for proving that no skill covers a job: use retro.'
---

# DStack Guide

Recommend one route and run none of it. Plugin references are shortlists. Read each candidate's `SKILL.md` and required references before recommending it: `SKILL.md` defines prerequisites, authority, completion checks, and stopping conditions. If a conflict stays unresolved, do not recommend that route.

## Answer in five steps

1. Restate the situation in one sentence. Choose one area: main flow, an on-ramp, a stance, codebase health, writing, skill maintenance, or session care. For another plugin, read its reference under Other plugins first.
2. If two routes fit equally, ask the one question that separates them, such as "Do you have an approved plan?" or "Is the cause known?". Wait for the answer before giving a route. Never list every option.
3. Give one route. If none fits, recommend `/skill:retro` in skill-gap mode to name the owner or document the gap. Give a pasteable command for each step and state why each step comes next. Combine compatible skills on one line when they fit one pass, such as `/skill:autoshot /skill:askme` or `/skill:autoshot /skill:fan-out`. Name prerequisites and the check that proves the route complete. Compounded skills keep their approval gates.
4. Add a stance from Stances only when the user names a pressure (less code, replace instead of patch, correctness by construction, evidence before claims) or when the step would otherwise bloat, patch around a problem, or assert without proof. Stack it in the same message as the step it shapes. Otherwise omit Stances.
5. Stop after recommending the route: run no step, install no plugin, dispatch no worker. A match or invocation grants no remote writes, including watch repairs. Every remote write requires a user request and approval of its action, target, and payload before sending. Commits require authorization.

## Host syntax and invocation rules

Use `/skill:<slug>` in omp or when the host syntax is unknown. In Claude Code and Devin, include the plugin prefix, such as `/dstack-core:<slug>` or `/dstack-git:worktree`. Codex uses `$<slug>`. Cursor and Antigravity pick `/<slug>` by name. Hermes Agent uses `<plugin>:<slug>`. For Grok, Kimi, and other hosts, use the documented form when known.

When a plugin is missing, Claude Code installs it with `claude plugin install <plugin>@dstack` and Codex installs it with `codex plugin add <plugin>@dstack`; give no install command for other hosts. Mark every skill with `disable-model-invocation: true` as `(user only)`, name it for the user to invoke, and never dispatch it.

For independent work, coupling-based orchestration, role panels, `orchestrate`, `fan out`, and `workflowz`, route to `/skill:fan-out`. For an ordered plan, route to `/skill:subagent-driven`. At the next dispatch, `orchestrate more` or `more workflowz` requests more ready work with disjoint writes, and `orchestrate max` requests all such work within host and provider limits. Inside a running `/skill:autoshot` chain, `orchestrate`, `workflowz`, `continue`, `go`, and `do it now` resume that chain, grant no approval, and start no new plan.

## The main flow: from request to shipped change

1. Ground the stack when versions or libraries matter. `/skill:ground-latest` enumerates every stack and tool behind new or changed claims (including examples, commands, and references) and grounds current stable or LTS versions before writing. `/skill:research` reads a named library's official documentation. `/skill:source-driven` ties framework code to that documentation while writing.
2. Clarify in plan mode. `/skill:askme` interviews until scope, referents, and acceptance criteria settle. `/skill:exhaustive` checks coverage of a state, decision, requirement, or behavior space against a second enumeration. `/skill:architect` designs a non-trivial unit or locates a codebase's weakest module. `/skill:clarify` lists ambiguity in a written request. `/skill:decide` resolves one fork and applies the choice. `/skill:autodecide` settles routine choices under your directives with approval gates intact. `/skill:generalize` states the rule implied by examples.
3. Plan. `/skill:plans` writes a plan preserving every outcome and constraint. `/skill:autoplan` reviews a plan or idea from four perspectives, separates mechanical choices, reversible taste, and changed premises in its register, and requires an independent verdict on the frozen plan bytes. Standalone runs stop with one host-specific offer line carrying the reviewed `artifact_sha256` and verifiable PASS reference (printing the offer grants no approval). Paired with `/skill:autoshot`, `/skill:autoplan` hands off an explicit implementation request carrying the quoted plan path, verified `artifact_sha256`, and approval evidence (never a bare path alone, which stays read-only) only when execution was explicitly requested, required plan approvals hold, and the file digest matches `artifact_sha256`. `/skill:spec-driven` handles unclear requirements or cross-module changes. `/skill:wayfinder` charts multi-session work as decision tickets first.
4. Manage tasks. `/skill:todos-update` owns three separate operations: literal `TODO ADD:` records one requirement native-first plus one durable record with partial-failure replay (branching before native append when a verified native-only item carries `requirement-source-write-failed` after a failed durable write, while a failed native append leaving neither record takes the normal add path); refinement splits vague pending items with one acceptance criterion each without inferring completion; resync reconciles the task list with the plan and tree and names one next action. Conflicting operations stop before writes.
5. Execute ordered work.
   - `/skill:autoshot` is the DStack 3.0 local delivery owner for bounded direct implementation, ready approved plans, and ordered contract layers (`mode:stack`). It requires explicit implementation intent: a plan path alone or advice writes nothing. Unformed ideas, cross-module specs, and `requirements-only` artifacts go through four-perspective planning and required approvals before editing. Reviewed-plan execution verifies the expected reviewed `artifact_sha256`, genuine PASS, and required approvals against the exact plan bytes before the first write (missing or mismatched evidence halts and routes back to `/skill:autoplan` without recasting as direct delivery). `mode:stack` requires local commit authority and stops at verified handoff without merging; native `stack:N` is rejected under `mode:local`. Evidence and verifier discovery stay independent: Git-metadata workspaces bind Git digests and non-Git workspaces bind an in-memory byte checkpoint with no side files; project files that define verifier commands supply native verifiers even in non-Git source archives, while workspaces whose files define no verifier commands (including metadata-only manifests) bind caller-supplied or acceptance-derived consumer checks. `prove` separates red-to-green defect checks, green-to-green preservation checks, and representative-fault guards while running every bound check on the final candidate. Review inheritance uses the full baseline test (newly reached defects in untouched code still block), convergence keys by candidate tree OID or non-Git byte digests (never patch ID), and its bundled references carry drift classification and disproved-premise handling.
   - `/skill:subagent-driven` dispatches an ordered plan's tasks sequentially and loads its synced `references/assumption-failure.md` when evidence disproves an approved premise. `/skill:fan-out` classifies coupling first (independent, ordered handoff, adversarial role panels), applying the fewer-than-two-concerns inline shortcut only to independent work so single-topic adversarial role panels still dispatch independent roles, and separates independent results before serializing shared state. Inline selections create no `.outline/fan-out/` ledger; dispatched routes create the run ledger only after selecting dispatch and before spawning the first worker. Combine `/skill:fan-out` with `/skill:subagent-driven` when a plan has independent tasks with disjoint writes.
   - `/skill:do-it-now` completes all authorized work without waiving approvals or failed gates.
6. Clean only what the request covers. `/skill:purge-slop-docs` cleans stale Markdown prose and maps anchors and inbound links before cuts (whole-file deletion needs file-specific approval). `/skill:tests-purge-unneeded` audits tests with proof before removal, checks dynamic, config, and export reach, and treats mutation prefilters as leads rather than proof. `/skill:simplify` simplifies code with unchanged behavior and in `autodecomplexify` mode ranks repository-wide causes by distinct downstream consumers. `/skill:sync-docs` separates current truth, compatibility floors, and historical claims, binds checked examples to producer and revision, reports drift by default, and applies only safe version or changelog fixes.
7. Verify and ship. `/skill:plans-complete` verifies implementation against the plan without running pending checks. `/skill:verification-before-completion` checks each claim against fresh evidence and inspects workload, limiter, spread, and noise floor on supplied measurements without re-benchmarking. `/skill:reviews` reviews one diff, branch, PR, or MR (`standard` or `depth`) and compares proved effects against the approved boundary after cold review to report collateral breaks. `/skill:commit` authors local atomic commits. `/skill:commit-push-pr` publishes a feature branch and PR or MR (`no-pull-request` pushes without a PR; never pushes to default or protected refs, force-pushes, or rewrites published history). For a checked-out verified unprotected non-default branch without a PR, name dstack-git's `/skill:commit-push-current` (user only). `/skill:autowatch` runs opt-in watches on one PR, a named set, all open changes, or Main CI under a required finite overall deadline and loads its synced `references/drift.md` on drift or finalization.
8. Close the loop. `/skill:retro` mines session evidence to repair confirmed skill or setup friction. `/skill:compound` captures one generalized invariant from a verified fix or closed session, keeping durable records separate from reader guides.

### At a phase boundary

Decide what happens to context when a phase ends, never mid-phase.

- Stay in the same session when the next phase needs this one's reasoning verbatim, such as planning into execution.
- Delegate a bounded piece with `/skill:subagent-driven` or `/skill:fan-out` when it can run without you.
- Use `/skill:handoff` only when work moves to another agent setup, directory, or colleague.
- After a break, `/skill:catchup` recovers prior session work and current status.
- When the user asks what changed since their last message and needs plain words plus decision items, use `/skill:recap-chat-changes`.

## On-ramps

Situations that start work and rejoin the main flow.

- Something broke. `/skill:grill-core` owns known local repairs (failing verifier, compiler error, traceback, pasted `FIX:` block, already-adjudicated local repair; scoped local repair only with `verified`, `incomplete`, `unverified`, or `stopgap`) and unknown or recurring failures (diagnosis first). An explicit full-pipeline delivery request for that fix goes to `/skill:autoshot`. `/skill:ci-fix` fixes red CI only (`fix`, read-only `classify`, or bounded `sweep`); let sweep or `/skill:autowatch` keep watching instead of re-invoking by hand.
- Work is stalled on a claimed blocker or dependency. `/skill:unblock` verifies live state, clears stale or authorized local obstacles, isolates dependency cycles, and narrows genuine external or decision walls to one concrete unblocking action without bypassing approvals or gates (code debugging belongs to `/skill:grill-core`, finishing unblocked work to `/skill:do-it-now`, and settling an unproved claim to `/skill:no-excuses`).
- Review feedback arrived. `/skill:resolve-pr-comments` handles GitHub PR or GitLab MR review threads, top-level comments, review bodies, and comment URLs. `/skill:resolve` handles local review (`analyze` or `reception`), audit-tool report batches, and mode-driven PR or MR triage (`summary`, `interactive`, `autonomous`). Both support single targets and `parallel:open` or `parallel:merged` follow-ups through `/skill:grill-core`. `/skill:review-fix-loop` schedules repeated repair batches without a watch, keys failed repairs by target, base, candidate tree OID, and normalized cause (never patch ID), and distinguishes prepared, uncertain, and confirmed send receipts. dstack-git's `/skill:watch-and-repair-pr` runs one PR or MR cycle, also keying failed repairs by candidate tree OID. `/skill:autowatch` passes its absolute watch expiry into `/skill:review-fix-loop` to cap all waits and stop before dispatch on expiry. `/skill:resolve-merge-conflicts` resolves stopped git merge, rebase, cherry-pick, or stash-pop conflicts.
- GitHub stacked PRs. `stacked PRs`, `PR Stack N`, `stack:N`, and native `https://github.com/OWNER/REPO/stack/N` URLs (docs checked 2026-12-18) apply only when the user asks for the stack itself in the verified repository. Stack `N` is not PR `N`, and recognition authorizes no action. Route by job: whole-stack review to `/skill:parallel-review`, one PR to `/skill:reviews`, one feedback sweep to `/skill:resolve-pr-comments`, repeated repair to `/skill:review-fix-loop`, a deadline-bounded watch to `/skill:autowatch`, publication to `/skill:commit-push-pr`, an explicit split to dstack-git's `/skill:atomic-issues-prs`, explicit landing to dstack-git's `/skill:gate-and-merge` (user only), and a local dependent plan to `/skill:autoshot` with `mode:stack`.
- Merge queues, trains, and native stack landing. Inspection is read-only and maintenance changes no membership. Only an explicitly user-invoked dstack-git `/skill:gate-and-merge` (user only), with separate human approval per enqueue, dequeue, auto-merge enable, or merge and read-back after each, may land. Plain auto-merge is not queue membership, and a queue or train entry does not prove merged ([GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [GitHub stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), [GitHub async merge](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously), [GitLab merge trains API](https://docs.gitlab.com/api/merge_trains/), [GitLab merge trains](https://docs.gitlab.com/ci/pipelines/merge_trains/), [`git merge-tree`](https://git-scm.com/docs/git-merge-tree), docs checked 2026-12-18).
- Audits and security. `/skill:audit-project` (`--quick` for one read-only bug audit) hunts bugs iteratively; `/skill:security-review` handles security assessments; `/skill:plan-review` gives a read-only plan verdict before execution; `/skill:parallel-review` reviews every issue, PR, or MR in named repositories or filters without changing draft status.
- Repository orientation and setup. `/skill:explore` maps an unfamiliar repository; `/skill:inits` records costly conventions in `AGENTS.md` with valid links and commands; `/skill:setup-repo` adds gitignore rules, hooks, and review rules; `/skill:strict-validation-setup` installs strict validation gates.
- Rebuilds and upgrades. `/skill:breaking-driven` with `/skill:refactor-break-compat` rebuilds or ports a codebase; `/skill:wayfinder` charts multi-session rebuilds; `/skill:fromzero` replaces a committed attempt from a clean pad; `/skill:ground-latest` with `/skill:deps-upgrade` settles dependency and version upgrades.
- Performance and eight-gate checks. `/skill:reduce-ci-time`, `/skill:reduce-compile-time`, and `/skill:reduce-testing-time` address one bottleneck each; `/skill:autowatch` inspects all eight gates in parallel on the pinned candidate under a finite deadline when the request names `autoresolve`, `full loop`, `all gates`, `slow ci`, `slow build`, `slow tests`, or `drift`.

## Stances

A stance changes how a step is done, not what it does. Stack it in the same message as the step it shapes, such as `/skill:architect /skill:tasty-abstraction` or `/skill:minimalism-driven /skill:breaking-driven`. Compound compatible workflow skills on one line, such as `/skill:autoshot /skill:askme` or `/skill:reviews /skill:security-review`.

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

`/skill:simplify` cleans module internals with unchanged behavior and in `autodecomplexify` mode ranks repository-wide causes by distinct downstream consumers. `/skill:codebase-design` makes cut-first codebase design decisions before adding structure. `/skill:architect` owns module boundaries, interfaces, and seams. `/skill:tasty-abstraction` classifies supplied wrappers read-only (`useful`, `bad`, `busy`, `unclassified`, picking one winner) and designs one shallow boundary.

`/skill:architecture-simplification` executes explicitly approved layout cuts. `/skill:organize-directories` moves directories while preserving history. `/skill:guillotine` removes residue across code, docs, tests, and config. `/skill:refactor-break-compat` removes a consumer-facing surface.

`/skill:docs-practices` decides whether a durable invariant record is needed (separate from reader guides), extracts contracts or ADRs, and checks them against code both ways. `/skill:no-comments` removes explanatory comments and verifies retained public docs after moving comments. `/skill:sloplint` reports code-quality findings and repairs only when authorized. `/skill:reduce-testing-time` with `select-only` selects checks for repeated verification without editing files or dropping tests. `/skill:contract-driven` guards API boundaries and separates HTTP protocol rules (RFC 9110 and RFC 9457) from application policy.

## Writing and visuals

`/skill:unslop` strips AI tells from prose while preserving glossary meaning, modals, negation, anchors, and prohibitions. `/skill:writing-for-agents` shapes agent-consumed documents and checks inbound links, triggers, and referenced commands when moving rules. `/skill:show-me` turns an explanation into a table, chart, diagram, or mockup. `/skill:brainstorm` refines supplied material. `/skill:ideate-multiple-agents` generates independent candidates.

## Skills themselves

For one task, `/skill:retro` in skill-gap mode names the owner or writes a missing-skill brief and stops without invoking the match. Across sessions, retro improves skills and setup from evidence unless `report-only` is set. Use `/skill:writing-for-agents` to author or edit a skill, and `/skill:skill-scanner` for a security audit before installing or shipping one. Deduplication, model retuning, and marketplace review live in `dstack-skills`.

## Session care

In `dstack-run`, `/skill:enforce-workflow-constraints` (user only) holds a bounded workflow to its boundaries. In `dstack-planning`, `/skill:let-fate-decide` (user only) picks among valid options when the user delegates the choice.

## Other plugins

Each plugin outside `dstack-core` has a reference beside this file. Read the reference whose domain matches the situation; its routes name every skill in that plugin.

| Reference | Read it when the situation involves |
|---|---|
| `references/dstack-planning.md` | framing a vague product idea, comparing options or viewpoints, a second opinion on a decision, cutting an overbuilt plan, state machines, goal-state contracts, 3D direction workflows, sharpening a task or prompt with domain practices |
| `references/dstack-code.md` | writing or reviewing code in a named language or framework, structural search and rewrite, unit mixing, a question about one symbol or file, agent-friendly CLIs |
| `references/dstack-review.md` | visual or per-finding review walkthroughs, one PR versus a whole GitHub PR Stack, adversarial interrogation, concealment patterns |
| `references/dstack-testing.md` | end-to-end journeys, exploratory sessions, chaos, load, simulation, metamorphic and differential testing, agent evals, browser or Electron testing, CLI and TUI verification, smoke tests, TLA+ or Alloy specs, reusable formal verification skills, native desktop windows, repeatable PTY checks |
| `references/dstack-git.md` | publishing a feature branch, direct branch push without a PR, maintaining a repository backlog, atomic pull request series and GitHub PR Stacks, worktrees, stacked commits, gating and merging pull request queues, issue triage |
| `references/dstack-run.md` | splitting work across subagents, dependency-wave scheduling, sizing a run, watching a target, a loop that misbehaves, feedback sweeps, playbooks, timed tasks, steps only a human can take, long autonomous runs |
| `references/dstack-infra.md` | CI/CD pipelines, releasing and deploying changes, deployment configuration, observability, cross-service trace forensics, Terraform HCL validation, local shell and `just` gates, workflow capacity |
| `references/dstack-security.md` | security findings and triage, CodeQL, fuzzing campaigns and harnesses, smart contracts, supply chain, crypto and zeroization audits |
| `references/dstack-research.md` | sourced research reports, drift between docs and code, GitHub solution search, how a code path works, why code or a design choice works a certain way |
| `references/dstack-knowledge.md` | saving and cleaning memory files, syncing after a gap, weekly reviews, summarizing past work, screen or voice feedback captures |
| `references/dstack-learn.md` | learning a concept, onboarding to a repository, courses and capstones, restating an unclear answer, reframing work with expert terms and analogies |
| `references/dstack-skills.md` | deduplicating skills or shared doctrine, retuning skills for a new model, marketplace review, a personal taste skill |
| `references/dstack-writing.md` | documentation, READMEs, copywriting, plain-language and STE rewrites in English, Korean, or French |
| `references/dstack-design.md` | UI design systems, prototypes, frontend fidelity, WCAG 2.2 AA accessibility audits, animation, visual benchmarks |
| `references/dstack-typescript.md` | TypeScript types, Node.js services, graceful shutdown, Node internals |
| `references/dstack-native.md` | C, C++, assembly, ABI, linking, ELF, GDB, sanitizers, kernels, Go, Zig cross-builds, reverse engineering, live process and syscall or library-call forensics |
| `references/dstack-rust.md` | Cargo, idiomatic Rust, async internals, FFI, unsafe code, cross-compilation, Rust debugging and build times |
| `references/dstack-performance.md` | measured optimization, hot paths, work-removing fastopt passes, heap profiling, SIMD, CPU kernels, first-load byte reduction, vetting benchmark claims, allocation and concurrency design |
| `references/dstack-marketing.md` | developer audience context, market listening, technical search, competitive intelligence, developer pricing, release notes, developer docs-led growth, open-source adoption, community and social drafts |
