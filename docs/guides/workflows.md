# Workflows

Choose the chain that matches the work. Use planning for unresolved scope, and verify the result against the agreed requirements before closing.

Chains are written in the harness-neutral form `/skill:<slug>`. Type each step as your harness spells it: `/<plugin>:<slug>` in Claude Code, `$<slug>` in Codex, or `/` and the skill name in Cursor; [using-skills.md](using-skills.md) has the table.

When no chain in the table fits, run `/skill:dstack-guide` with your situation: it routes to the skills and order that apply and runs none of them.

| Workflow | Chain | When not to use it |
|---|---|---|
| Clarify an ambiguous request, then plan (usually inside harness plan mode) | `/skill:askme` → `/skill:plans` or `/skill:autoplan` → `/skill:todo-add` only on the literal `TODO ADD:` trigger → `/skill:todos-enhance` | The request already states sharp acceptance criteria and fits one session |
| Plan a build that outgrows one session (usually when working without plan mode) | `/skill:wayfinder` → `/skill:todo-add` only on the literal `TODO ADD:` trigger → `/skill:todos-update` only to resync existing tasks | One agent finishes the work in one session with no handoff |
| Execute an approved plan with subagents | `/skill:subagent-driven` → `/skill:verification-before-completion` | The plan fits one agent, and delegation costs more than it saves. |
| Fan out independent work | `/skill:parallel-launch` → `/skill:do-it-now`, or `/skill:diamond-task` for a single large change with disjoint write sets | The tasks share mutable state or must run in a strict order; `diamond-task` covers only disjoint assignments that partition one large change |
| Re-derive a bloated module from scratch | `/skill:minimalism-driven` ↔ `/skill:breaking-driven` → `/skill:refactor-break-compat` → `/skill:architect` | A focused patch fixes the defect without touching the structure. |
| Ground unfamiliar or outdated stack assumptions against current official sources before writing code | `/skill:research` → `/skill:ground-latest` → `/skill:source-driven` | You already know the stack and its current version. |
| Match an implementation against every edge case of a written specification | `/skill:exhaustive` → `/skill:validation-first-driven` for stateful protocols → `/skill:tests-purge-unneeded` only for a test audit | No contract exists yet, as in an early exploratory spike |
| Run a clean documentation pass | `/skill:good-readme` only for a README (requires `dstack-writing`) → `/skill:docs-writing` (requires `dstack-writing`) → `/skill:sync-docs` only when behavior changed → `/skill:unslop` → `/skill:purge-slop-docs` | One file changed and no index or guide points at it |
| Author a new skill | `/skill:retro` (skill-gap mode) → `/skill:writing-for-agents` → `/skill:unslop` → `/skill:humanizer-ste` (requires `dstack-writing`) → `/skill:taste` | The skill index already holds a skill that covers the job |

Use `reviews` for one change, `plan-review` for a plan, and `parallel-review` for a set of issues, PRs or MRs. A draft still gets reviewed without changing its draft status. `autowatch` owns continuous delivery and watch requests; `review-fix-loop` schedules batches and `watch-and-repair-pr` handles one cycle. Review does not grant permission to publish or mutate a target.

## Example workflow invocations

In Claude Code, install the plugins for these workflows from the `dstack` marketplace added from `gosuda/The-Dalcom-Skills`:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-planning@dstack
claude plugin install dstack-code@dstack
claude plugin install dstack-run@dstack
claude plugin install dstack-knowledge@dstack
```

In Claude Code, invoke workflow steps using each plugin's verified namespace:

- Clarify, plan, and refine: `/dstack-core:askme` → `/dstack-core:plans` → `/dstack-core:todo-add` → `/dstack-core:todos-enhance`
- Map structure and options: `/dstack-planning:minimap`
- Structural AST edits: `/dstack-code:ast-grep`
- Execute with subagents: `/dstack-core:subagent-driven` → `/dstack-core:verification-before-completion`
- Partition large issues: `/dstack-run:diamond-task`
- Sync mental models: `/dstack-knowledge:mutual-sync`
