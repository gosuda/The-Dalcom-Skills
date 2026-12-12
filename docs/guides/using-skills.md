# Using skills

## Invoke one skill

Type the skill's name before a request, in the form your harness uses:

| Harness | Explicit invocation | Example |
|---|---|---|
| Claude Code | `/<plugin>:<slug>`; plugin skills are namespaced by plugin id | `/dstack-core:todos-update`, `/dstack-planning:minimap`, `/dstack-code:ast-grep`, `/dstack-run:diamond-task`, `/dstack-knowledge:mutual-sync` |
| Codex | `$<slug>`, or `/skills` to pick from a list | `$todos-update`, `$minimap`, `$ast-grep`, `$diamond-task`, `$mutual-sync` |
| Cursor | Type `/` and pick the skill by name | `/todos-update`, `/minimap`, `/ast-grep`, `/diamond-task`, `/mutual-sync` |
| omp | `/skill:<slug>`; plugin skills load under their bare slug | `/skill:todos-update`, `/skill:minimap`, `/skill:ast-grep`, `/skill:diamond-task`, `/skill:mutual-sync` |
| Devin | `/<plugin>:<slug>`; plugin skills are namespaced by plugin id | `/dstack-core:todos-update`, `/dstack-planning:minimap`, `/dstack-code:ast-grep`, `/dstack-run:diamond-task`, `/dstack-knowledge:mutual-sync` |

Grok and Kimi load the same skill tree; each harness's own documentation gives its explicit-invocation form. Hermes Agent loads a plugin's skills as `<plugin>:<slug>`, for example `skill_view("dstack-writing:humanizer-plain")`. The guides in this directory write a step as `/skill:<slug>` when the harness does not matter.

Names are exact: `todos-update` loads one skill, and a near miss loads nothing.

## Stack invocations

Several invocations in one message compound left to right in the order you wrote them. You can stack a stance with a workflow skill or combine compatible workflows on one line, for example `/dstack-core:autopilot /dstack-core:askme` in Claude Code (`/skill:autopilot /skill:askme` in omp), while keeping each skill's approval and authority boundaries intact.

## Match by trigger

A skill can also load when your request matches its description trigger. Every description opens with a routing phrase such as `Use when`, and `scripts/check-skill-routes.mjs` rejects a description that states no trigger. When you phrase a request as the situation a skill names, that skill loads without an explicit invocation.

The exception is a skill whose frontmatter sets `disable-model-invocation: true`, for example `commit-push-current`: it runs only when you invoke it by name, so the model never starts a side-effecting workflow on a phrase match.

## Pass arguments

Words after the invocation pass through to the skill, including file references. Two shapes from real transcripts:

```text
/dstack-core:unslop @skills/
```

```text
/dstack-core:unslop clean this draft local://skill-foundry-plan.md
```

Point the skill at the material and state the job in the same line.

## Choose between overlapping skills

When you cannot tell which skill fits at all, ask `dstack-guide` with your situation (`/dstack-core:dstack-guide` in Claude Code, `$dstack-guide` in Codex): it names one route, what each step does, and what must exist first, and it runs none of it.

Most descriptions end with a `Not for ...` clause that names the narrower skill. Read it and reach for the narrower one.

`todos-update` resyncs a task list that drifted from the tree. `todos-enhance` sharpens tasks that read as vague headings. Each names the other as out of scope, so a stale list calls for the first and a coarse list calls for the second.

## Prove a gap

When no skill fits, run `retro` in skill-gap mode. It names the owning skill or writes a missing-skill brief that proves the gap. It never invokes the match; you decide what to do with the answer.

## Install plugins and skills

Install plugins from the `dstack` marketplace added from repository `gosuda/The-Dalcom-Skills`:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-planning@dstack
claude plugin install dstack-code@dstack
claude plugin install dstack-run@dstack
claude plugin install dstack-knowledge@dstack
```

Devin has no marketplace step; install the repository root once and its meta-plugin installs every module:

```shell
devin plugins install gosuda/The-Dalcom-Skills --yes
```

To install a single skill without installing an entire plugin, use `gh skill install` with the exact repository path in `gosuda/The-Dalcom-Skills`:

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-core/skills/askme \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Prefer this when one trigger is all you need from a large plugin.

Any claim about harness behavior beyond this page needs a check against [`distribution-surfaces`](../specs/distribution-surfaces.md), which carries tiered, dated evidence for each surface.
