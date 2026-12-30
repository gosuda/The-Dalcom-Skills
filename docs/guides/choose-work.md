# Choose work

Pick the mode that matches what you asked for. Advice changes nothing, planning stops at a plan, delivery produces one observed local result, narrow repair fixes one named defect, and maintenance runs only when you opt in.

Chains below are written in the harness-neutral form `/skill:<slug>`. Type each step as your harness spells it: `/<plugin>:<slug>` in Claude Code and Devin, `$<slug>` in Codex, `/skill:<slug>` in omp, or `/` and the skill name in Cursor. [Invoke skills](invoke-skills.md) has the full table, and [First change](first-change.md) walks through one delivery run end to end.

When no route below fits, run `/skill:dstack-guide` with your situation. It routes to the skills and order that apply and runs none of them.

## Advice

Asking how or why something works, or asking for a recommendation, edits nothing.

- "Explain how to preserve the order in `filter.sh`" stays advice. No file changes.
- "Where do I start?" goes to `dstack-guide`, which recommends one route and runs none of it.
- "How does this feature work now?" traces the current code path through `how`.
- "Why was it built this way?" is a historical question. `how` takes its historical branch: a chronological decision trail with citations, gaps named where evidence runs out, and no intent inferred from present code.

## Planning

When the target, acceptance criteria, or authority is unsettled and implementation is not yet requested, plan first and implement nothing. `autoplan` reviews a plan or idea and stops at a reviewed plan; `plans` on its own prepares the plan. A plan-only request stays plan-only even when its subject could be implemented. When implementation is explicit but the contract is not ready, `autopilot` launches `autoplan` as its planning stage instead of editing directly.

- Clarify an ambiguous request, then plan: `/skill:askme` then `/skill:plans` or `/skill:autoplan`, then `/skill:todos-update` only on the literal `TODO ADD:` trigger or to refine pending items. Skip this chain when the request already states sharp acceptance criteria and fits one session.
- Plan a build that outgrows one session: `/skill:wayfinder` then `/skill:todos-update` only to resync existing tasks. Skip it when one agent finishes the work in one session with no handoff.
- Execute an approved plan with subagents: `/skill:subagent-driven` then `/skill:verification-before-completion`. Skip delegation when the plan fits one agent and the overhead costs more than it saves.

## Bounded delivery

`autopilot` is the end-to-end delivery route: bind the target and acceptance, make the change, show the observed difference on your input, and finish with independent review. When explicit implementation intent lacks a decision-complete contract, it launches `autoplan` first and executes only the exact plan version that was reviewed and approved. No command or skill name is needed to select it: a plain imperative at a named target that states an observable result and what must stay true ("Fix `filter.sh` so repeats keep first-seen order. Change only `filter.sh`.") is implementation intent. Explicit full delivery of a named failing test selects `autopilot` too. It is also the default outcome of any other direct, bounded implementation request that no narrower route owns, and of an explicit request to execute a ready plan. A named path alone, a quoted request, advice, and a plan-only request grant no write.

A sufficient delivery request carries four parts: the observable result at the named target, one discriminating example that the accepted answer passes and a plausible rejected answer fails, the preserved invariant, and a matching verifier that separates the two. The order example discriminates by output order: `beta, alpha` keeps `beta` first and `alpha, beta` does not, so a check that only counts unique lines proves nothing. A second shape, outside ordering: "In `grades.py`, make `letter(90)` return `A`. `letter(89)` must stay `B`, and scores below 60 must stay `F`. Change only `grades.py`." The pair 90 against 89 separates `>=` from `>` (only `>=` passes), the 89 and below-60 results are the preserved invariant, and a check exercising all three values fails before the change and passes after, while a check of 89 alone passes both answers. If a part is missing and cannot be read from a spec, test, or confirmed example already in the tree, one question settles it before any write. Nothing here starts a daemon, a maintenance loop, or a blanket write: selection covers only the named bounded target.

- The [first change](first-change.md) example, in plain words with no prefix: "Fix `filter.sh`. Remove repeats in first-seen order, including one empty line. Change only `filter.sh`." Naming `/skill:autopilot` (in your harness form) selects the same route, and changes nothing about authority.
- Fan out independent work: `/skill:fan-out` then `/skill:do-it-now`, or `/skill:diamond-task` for a single large change with disjoint write sets. Shared mutable state or a strict order rules this out; those cases need ordered handoff or one writer.
- Re-derive a bloated or defensive-patchwork module from scratch: `/skill:minimalism-driven` and `/skill:breaking-driven` to demolish interior buildup from its consumer contract and enforce offensive fail-fast invariants, then `/skill:refactor-break-compat` when consumer-facing surfaces move across callers with zero shims, then `/skill:architect`. Stack `/skill:offensive-driven` when a replacement-first pass spans code, docs, plans, or research. A focused root repair on sound structure does not need this chain. A codebase-wide, cut-first design decision belongs to `codebase-design`. Module interfaces, and a survey that deepens an existing architecture, belong to `architect`.
- Ground unfamiliar stack assumptions before writing code: `/skill:research` then `/skill:ground-latest` then `/skill:source-driven`. Skip it when you already know the stack and its current version.
- Match an implementation against every edge case of a written specification: `/skill:exhaustive-coverage`, then `/skill:validation-first-driven` for stateful protocols, then `/skill:tests-purge-unneeded` only for a test audit. This chain needs a contract first; it does not apply to an early exploratory spike.
- Remove work by construction in one named region, quickly and without new complexity: use `fastopt` (requires `dstack-performance`). It leaves its changes uncommitted and keeps a change with a neutral result, labeled `no measurable difference`. A change that adds complexity belongs to the measured `optimize` path instead.

## Narrow repair

A named local defect, a `FIX:` block, or a failing verifier selects `grill-core` for a scoped local repair: diagnose first when the cause is unknown, repair, and rerun the real verifier. It never commits, switches branches, installs, publishes, or contacts a provider on its own. A CI failure selects `ci-fix` instead. No command is needed here either: "`test_letter` fails, `letter(90)` returns `B`; fix it" selects `grill-core`, because the test already specifies the expected result. The same `grades.py` job stated as a new result, or explicitly requested as full delivery of the named failing test, is bounded delivery instead. Explaining a failure or asking for a repair plan is neither: it edits nothing.

- Targeted feedback on one thread, comment URL, top-level comment, or review body goes to `resolve-pr-comments` when that single item is the whole job. It never expands one URL into a stack or a backlog. With no target, it covers all open PRs or MRs in the selected repository. `resolve` owns local review feedback and audit-tool report batches, and it also takes PR or MR batches in `summary`, `interactive`, or `autonomous` mode.
- A recorded local failure that needs call-level evidence goes to `runtime-forensics`, which loads its trace patterns only for that diagnosis and reports cause and evidence without repairing source.
- A clean documentation pass: `/skill:good-readme` only for a README (requires `dstack-writing`), then `/skill:docs-writing` (requires `dstack-writing`), then `/skill:sync-docs` only when behavior changed, then `/skill:unslop`, then `/skill:purge-slop-docs`. One changed file with no index or guide pointing at it does not need the chain.
- Author a new skill: `/skill:retro` in skill-gap mode, then `/skill:writing-for-agents`, then `/skill:unslop`, then `/skill:humanizer-ste` (requires `dstack-writing`), then `/skill:taste-audit` (requires `dstack-planning`). Skip it when the skill index already holds a skill that covers the job.

Blocked recovery: "continue" or "retry" after a blocked or incomplete run resumes only that identified run at its single unblocking action, on the same subject and scope. It starts no new delivery or repair, widens nothing, and begins no automatic loop. With no identified active run, those words select nothing. A stalled claimed blocker with no active run belongs to `unblock`, not to delivery or repair.

## Opt-in maintenance

Watch and repair loops run only on an explicit request, with a finite deadline. When the request names no target, `autowatch` and `review-fix-loop` cover all open PRs or MRs in the selected repository, while `watch-and-repair-pr` always takes exactly one PR or MR. Nothing below starts by inference from a local repair.

Use `reviews` for one change, `plans-review` for a plan, and `parallel-reviews` for a set of issues, PRs, or MRs. A draft still gets reviewed without changing its draft status. `autowatch` owns watch intake and closeout, `review-fix-loop` schedules repeated batches with one cycle per pinned open target per tick, and `watch-and-repair-pr` handles one cycle. `automaintain` classifies issues and PRs and proposes labels or missing-information requests for a named scope. Review does not grant permission to publish or mutate a target, and no repair loop lands a change.

When the user names native GitHub stacked PRs by an exact spelling of `stacked PRs` or `PR Stack`, such as `PR Stack 42 in OWNER/REPO` or `stack:42` with a verified repository, treat the naming as scope that identifies the stack to resolve, and detect the purpose before routing on that scope. Stack 42 is not PR 42, and `reviews` stays scoped to one change and does not expand to the stack. Only an explicit whole-stack review routes the set to `parallel-reviews`, which binds the reported members in order to their current refs and full head SHA, reviews a draft member without changing its draft status, reviews parents before children, and excludes unrelated PRs. Repeated repair and recheck until clean routes to `review-fix-loop` with the stack identifier as scope only. If no purpose is stated, ask for the operation. An explicit PR list and a GitLab MR chain are not native PR Stack membership. A partial or mismatched response stops the review so it can be refreshed instead of widening the set. Naming a stack selects the work, not the operation. A request to resolve feedback includes the verified repair push, a reply and resolution of addressed threads. Read each action back and leave disputes open. It does not include merging.

For a GitHub merge queue, a GitLab merge train, or a native PR Stack landing, inspection is read-only, maintenance is review, watch, or repair that changes no membership, and landing is separate. Only an explicitly user-invoked `/skill:gate-and-merge` (user only), with separate per-operation human approval and read-back, may enqueue, dequeue, enable auto-merge, or merge; plain auto-merge is not membership, and a queued or train entry does not prove merged ([GitHub merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [GitHub stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), [GitHub async merge](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously), [GitLab merge trains API](https://docs.gitlab.com/api/merge_trains/), [GitLab merge trains](https://docs.gitlab.com/ci/pipelines/merge_trains/), [`git merge-tree`](https://git-scm.com/docs/git-merge-tree), docs checked 2026-12-18).

Example: the maintainer asks `/skill:parallel-reviews review PR Stack 42 in OWNER/REPO`, and the review resolves stack 42 in that repository only, pins every reported member head, and posts nothing for a member whose head moved since selection until it is refreshed.

## Claude Code namespaces

In Claude Code, install the plugins for these workflows from the `dstack` marketplace added from `gosuda/The-Dalcom-Skills`:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-planning@dstack
claude plugin install dstack-code@dstack
claude plugin install dstack-run@dstack
claude plugin install dstack-knowledge@dstack
```

Invoke workflow steps using each plugin's verified namespace. Clarify, plan, and delivery: `/dstack-core:askme`, `/dstack-core:plans`, `/dstack-core:todos-update`, `/dstack-core:autopilot`. Map structure: `/dstack-planning:minimap`. Structural AST edits: `/dstack-code:ast-grep`. Execute with subagents: `/dstack-core:subagent-driven` then `/dstack-core:verification-before-completion`. Partition large issues: `/dstack-run:diamond-task`. Fan out independent work: `/dstack-core:fan-out`. Sync mental models: `/dstack-knowledge:mutual-sync`.
