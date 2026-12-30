# DStack Core

Cross-project workflows for planning, implementation, review, verification, and delivery.

90 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-core@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-core@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-core@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-core --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-core --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-core@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-core/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-core:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-core:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| architect | Use when non-trivial code needs a design, codebase architecture needs improving through survey and deepening, or one module needs targeted interface narrowing, seams, or testability. |
| architecture-simplification | Use when the user explicitly asks to simplify an architecture, collapse modules or crates, or cut a dependency graph within approved boundaries. |
| askme | Use when eliciting intent/scope/referents or gating long/bundled/high-stakes/hard-to-undo work: exhaustive/collaborative/adversarial/grill/gate/batch/interview/proposal/pairing. |
| audit-project | Use when the user says "audit my code", "find all the bugs", "review until clean", or "grill my changes", or names one GitHub stack layer or stack (stack:<NUMBER>, PR Stack <NUMBER>, stacked PRs) to audit. |
| autodecide | Use when the user delegates routine choices for the session under a goal, rules or named directives. |
| autopilot | Use when a request asks for a new or changed outcome at a bounded target, full delivery of a fix, execution of an approved plan, implementation work that needs autoplan planning first, ordered contract layers with mode:stack, or an immediate approval reply to one execution preview. |
| autoplan | Use when the user runs /autoplan on a plan or idea. |
| autowatch | Use when the user asks for autonomous end-to-end work from request to an open PR or MR, or asks to watch and iteratively or continuously resolve PR comments, PR CIs, PR conflicts, and Main CI across one PR, a GitHub stack named by a stack URL or stack:N, all open PRs, a repository, or a bare or unqualified watch request defaulting to all open PRs/MRs in the selected repository, or names autoresolve, full loop, all gates, slow ci, slow build, slow tests, or drift to inspect all eight gates in parallel on the pinned candidate. |
| brainstorm | Use when capturing or refining notes, a transcript, a brain dump, or an existing idea, or when a concrete visual question is clearer shown in a local browser. |
| breaking-driven | Use when bloated or high-entropy code needs breaking-driven re-derivation from its contract, demolishing old implementations and cutting over interior and in-scope exported APIs without shims or deprecation cycles, or when the user says "this module is bloated" or "break it and rebuild". |
| catchup | Use when the human returns after a gap, cannot follow the project, asks what happened, wants to recover prior session work and current status before resuming, or wants a visual HTML recap page. |
| ci-fix | Use when "CI is red", "fix the checks", or "make CI green" on a PR, branch, or default branch (Main CI), one check needs classifying, or a bounded sweep runs. |
| clarify | Use when the user says "clarify", "what is ambiguous here", or when a prompt or spec reads as under-specified before planning. |
| codebase-design | Use when codebase-wide design or refactoring needs a cut-first decision before adding structure. |
| commit | Use when asked to commit working-tree changes as typed atomic local commits. |
| commit-push-pr | Use when asked to commit and push a feature branch, open or update a pull request or merge request, add review evidence to a PR body, or reshape and annotate a pull request for review. |
| complexity-grill | Use when a user wants to identify the true sources of complexity qualitatively before counting metrics. |
| compound | Use when a verified fix or closed knowledge-work session yields a generalized well-abstracted invariant with enforcement or proof and material consequence, or existing solution docs need bounded refresh. |
| constraint-driven | Use when no quality bar is written down, when setting up constraints, or when implementing under non-negotiable budgets, limits, or API rules. |
| contract-driven | Use when crossing a public API boundary, guarding complex invariants, or hardening untrusted input or integration seams. |
| decide | Use when the user has a fork and wants it resolved and applied, not explored: "decide this", "choose the path", or "decide and fix it". |
| deps-upgrade | Use when dependency versions in manifests and lockfiles must be selected and landed: batching upgrades for CVEs, a major release, forced compatibility, or a scheduled or vulnerability-triggered sweep. |
| do-it-now | Use when the user asks to finish the whole task now, clear active todos, or unblock undone implementation without deferred phases or follow-up remainders, or says do it now, do all, don't ask, do not stop, run until done, or be autonomous. |
| docs-practices | Use when deciding whether a durable document, ADR, plan, or spec is needed, checking its invariant quality, scope, and naming, extracting lasting contracts or ADRs from work, or checking active contracts and ADRs bidirectionally against code. |
| doubt-driven | Use when a non-trivial decision sits under uncertainty and correctness matters more than speed. |
| dstack-guide | Use when the user asks which dstack skill or chain of skills to use for a situation and names no skill, which route to take across skills, or what must exist before a named skill. |
| exhaustive-coverage | Use when asked to prove coverage, find missing cases, or enumerate state, decision, requirement, or behavior space. |
| explore | Use when asked to explore the codebase to map structure, symbols, and dependencies. |
| fan-out | Use when work splits into independent sub-tasks or cross-domain research, decomposes across phased waves (audits, migrations, research sweeps, or scale one context cannot hold), needs coupling-based orchestration across subagents or role panels, or the user says orchestrate, orchestrate more, orchestrate max, fan out, workflowz, more workflowz, or workflow DAG. |
| from-first-principles | Use when a user wants to rebuild a design, organization, or API from primitives, integrate a new requirement by redesigning an existing design from scratch, or prune a design or codebase until only primitives remain as a first-principles map. |
| fromzero | Use when replacing a greenfield attempt with a clean pad of verified requirements. |
| generalize | Use when asked to derive the general rule a request carries as examples instead of a stated rule, then bound it. |
| grill-core | Use when a plain-language request asks to fix an existing contract that is observably broken (a named failing test or verifier, crash, traceback, compiler error, or other known local bug), when diagnosing an unknown failure or recurring fault class, when implementing an already-adjudicated local repair (a pasted FIX: block, or one routed from resolve or resolve-pr-comments), when adjudicating one PR/MR, one member of an explicitly named native GitHub PR Stack, or a local feedback batch, or when auto-fetching open or merged PRs and MRs to resolve in parallel (merged via follow-up PRs). |
| ground-latest | Use when starting or scaffolding a codebase or service, migrating, refactoring, or picking a language, framework, or dependency, or when the user asks for the latest version, an LTS version, or the modern way. |
| guillotine | Use when dead, duplicate, superseded, or generated residue must leave more than one artifact class of a repo or subsystem, preserving behavior. |
| handoff | Use when work reaches a session boundary or the user asks to hand off, delegate, or get a clipboard-ready prompt. |
| ideate-multiple-agents | Use when the user wants divergent ideas or an independently generated candidate pool grounded in the working repository. |
| inits | Use when onboarding to a repository, capturing costly conventions, constraints, or rationale, or improving AGENTS.md. |
| minimalism-driven | Use when writing or restructuring code, before adding a helper, wrapper, config key, or dependency, or when the user asks for minimal or DRY code. |
| necessary-work | Use when work is about to grow past the ask, the task may already be done, or the user requests only the minimum. |
| no-check | Defer all tests and validation until the complete change is ready, then verify it before delivery. |
| no-comments | Use when asked to remove source comments by replacing them with clear code or accessible documentation. |
| no-excuses | Use when a material claim rests on missing proof, an untested assumption, or unresolved counterevidence that investigation can still settle. |
| no-micromanage | Use when executing or delegating engineering work without step-by-step confirmation prompts, routine tactical check-ins, or procedural worker scripts, driving offensive and breaking-driven changes by contract and invariants. |
| no-naive-test | Use when writing, updating, or auditing tests so every test reduces real behavioral uncertainty through an independent oracle at a public seam, rejects mock echoes and snapshot pins, and survives breaking-driven internal rebuilds. |
| offensive-driven | Use when replacing a broken assumption or tangled structure from its contract across code, architecture, docs, plans, or research, or when enforcing offensive fail-fast invariants instead of defensive internal guards and incremental patches. |
| organize-directories | Use when a directory layout needs deciding, when a directory tree needs rebuilding because it is hard to read or its files are hard to find or have no obvious home, or when files must move without breaking imports, build files, or doc links. |
| parallel-reviews | Use when reviewing every issue, PR, or MR in named repositories or filters, or one named GitHub stack (stack:<NUMBER>, PR Stack <NUMBER>, stacked PRs with a stack number or containing PR, or the stack containing a named PR), with independent per-target reviewers and duplicate-safe comments. |
| plans | Use when multi-step work needs a structured implementation plan, new or revised, that preserves outcomes and constraints. |
| plans-complete | Use when an implemented plan must be proven complete against the working tree before closing, shipping, or reporting done. |
| plans-review | Use when a plan needs an independent read-only assessment before execution. |
| plans-thorough | Use when a new or existing implementation plan must leave no open decisions and pass an independent correctness and sanity check before handoff. |
| proof-driven | Use when property-based testing, theorem proving in Lean or another prover, or formal proof tactics require zero unproven properties, built as modules that check inside a complexity and compute budget. |
| purge-slop-docs | Use when a human asks to purge stale docs, clean Markdown, or reorder the documentation hierarchy. |
| recap-chat-changes | Use when the user asks what changed since their last message and needs plain words plus action items they can decide from the reply alone. |
| reduce-ci-time | Use when CI wall time, queue wait, or build minutes are too high and the pipeline needs measured tuning or a contract-first rebuild, or when auditing workflow capacity, duplication, runner compatibility, and required-check safety (mode: audit-only). |
| reduce-compile-time | Use when a local or CI build takes too long and its dependency graph, build units, profile, linker, cache (sccache/ccache), Cranelift dev backend, or debug info need rebuilding or retuning from the toolchain timing report. |
| reduce-testing-time | Use when test wall time, per-test cost, or serial bottlenecks need reduction without weakening assertions or dropping invariants. |
| refactor-break-compat | Use when modernizing APIs, breaking and cutting over exported or internal contracts, removing compat shims, deprecation cycles, or feature flags, or rewriting a subsystem cleanly with zero dual paths. |
| research | Use when researching a named library, framework, SDK, API, or service, or finding a migration guide. |
| resolve | Use when resolving local review feedback (analyze or reception), an audit-tool report batch, or hosted feedback across all open PRs or MRs in parallel by default, filtered GitHub PR or GitLab MR feedback batches (summary, interactive, autonomous, parallel:open, or parallel:merged via follow-up PRs), or an explicit GitHub native PR Stack / stacked PRs batch (stack URL, stack:N, or the stack containing a named PR). |
| resolve-merge-conflicts | Use when a merge, rebase, cherry-pick, or stash pop stops on conflicts, or when open PR/MR merge conflicts need parallel discovery and repair in a repository or explicit scope. |
| resolve-pr-comments | Use when resolving GitHub PR or GitLab MR review threads, top-level comments, and review bodies across all open PRs or MRs in parallel by default (or a single named PR/MR, explicit current branch, comment/thread URL, explicit GitHub PR Stack or stacked PRs by stack URL or stack:N, or parallel:open and parallel:merged with auto-followup PRs). |
| retro | Use when finished work needs an evidence-backed look-back (a session, period, milestone, or cycle), when session history or skill invocations should be mined for friction, repeated workflows, preferences, or skill gaps, when a task needs proof that a skill does or does not cover it, or when skills, instructions, or setup should be improved from that evidence. |
| review-fix-loop | Use when review and repair must repeat iteratively or continuously until green across local diffs, open GitHub PRs or GitLab MRs (comments, CIs, conflicts), a GitHub stack named by a stack URL or stack:N, Main CI, or auto-followup PRs for merged PRs, including bare or unqualified hosted requests defaulting to all open PRs/MRs, requests to resolve comments, conflicts, and CI failures on all open PRs together or to fetch and resolve the latest ones again after a wave. |
| reviews | Use when asked to review a named diff, pull request, one named member of a GitHub stack, merge request, code changes, snippet, or branch for bugs, regressions, tests, standards, or a deep multi-pass audit (standard or depth mode). |
| security-review | Use when changes touch auth, parsing, dependencies, network, or pre-release, or a diff or baseline needs regression review, or the user asks for a security review, vulnerability audit, or OWASP review of a supplied file, diff, or component, covering injection, XSS, auth, or crypto, with high-confidence findings only (mode: confirmed), or an API, configuration schema, cryptographic interface, authentication surface, or library design is audited for misuse resistance or footguns at a caller-named target (mode: edges, inline or delegated specialist). |
| setup-repo | Use when the user asks to set up a repository: deterministic gitignore, repository-native pre-commit hooks, or REVIEW.md and CONTRIBUTE.md rules that enforce anti-slop, anti-spaghetti, and offensive-minimalism defaults. |
| show-me | Use when asked to show/diagram: comparison table, data record, metric card, stepper, mockup, numeric chart, interactive explainer. |
| simplify | Use when the user asks to autodecomplexify or simplify a change-set, diff, branch, module, file set, or dependency slice without losing required behavior, or to refactor through a behavior-preserving restructure that pins the contract and migrates callers, removing dead code, unused settings, and redundant wrappers or routing structural cuts to the owning level. |
| skill-scanner | Use when a user asks to scan, audit, or validate a skill for security issues. |
| sloplint | Use when running sloplint, interpreting its findings or exit status, configuring an explicitly requested scan, or fixing reported code-quality defects in any language it supports. |
| source-driven | Use when writing or verifying framework-specific code, boilerplate, or a documented, correct implementation. |
| spec-driven | Use when starting a project or feature, requirements are unclear, or a change crosses modules. |
| strict-validation-setup | Use when a user invokes a strict-mode validation or verifiable-goals loop setup. |
| subagent-driven | Use when a user says execute with subagents or orchestrate, or hands over an ordered multi-task plan. |
| sync-docs | Use when a behavioral diff may have left docs or CHANGELOG stale. |
| tasty-abstraction | Use when a user wants to design an abstraction boundary that collapses a complex implementation into a simpler interface without leaking internal state, classify abstractions as useful, bad, or busy, or keep one shallow level. |
| tests-adversarial | Use when hardening error handling, validating boundary behavior, or hunting silent failures. |
| tests-practices | Use when developing a fix or feature test-first, plan a TDD build, work red-to-green in slices, or choose a testing style for a clause. |
| tests-purge-unneeded | Use when a legacy, slow, or duplicate test suite needs purging, a post-refactor sweep is due, or types cover a contract. |
| to-greenfield | Use when the user says greenfield this or rescue this codebase, names a field (dark, red, blue, or brown), or diagnoses a subsystem. |
| todos-update | Use when a message contains `TODO ADD: <requirement>` to record one requirement, when tasks are too vague or read as headings and need refinement into executable work, or when the user asks to update todos, resync the task list, say what to do next, or plan and tree have drifted apart. |
| type-driven | Use when modeling a domain, encoding a state machine, hardening APIs, making invalid states unrepresentable, or parsing instead of validating. |
| unblock | Use when a task, run, build, gate, or blocked backlog item is stalled on an obstacle, claimed blocker, dependency, or missing prerequisite and must be diagnosed and cleared to a real next action. |
| unslop | Use when prose is drafted or edited, reviewed for AI tells, or the user asks to remove AI patterns, humanize, or add voice. |
| validation-first-driven | Use when protocols, workflows, concurrency, or lifecycle state need states, transitions, and temporal properties, modeled as small machines inside a complexity and compute budget. |
| verification-before-completion | Use when a task, feature, or fix is called done, complete, finished, or fixed, or before a commit, PR, or next task. |
| wayfinder | Use when a greenfield project or large feature build will not fit in a single agent session and the route must be charted as decision tickets first. |
| writing-for-agents | Use when creating or editing a skill (its SKILL.md, directory, contents, or routing), writing skills, authoring or restructuring another agent-consumed document such as an AGENTS.md, CLAUDE.md, or rules file, or deciding a skill split-or-monolith disclosure question. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
