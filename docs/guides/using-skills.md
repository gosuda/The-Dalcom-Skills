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

Grok and Kimi load the same skill tree; each harness's own documentation gives its explicit-invocation form. Hermes Agent loads a plugin's skills as `<plugin>:<slug>`, for example `skill_view("dstack-writing:humanizer-plain")`. The guides in this directory write a step as `/skill:<slug>` when the harness does not matter. Antigravity CLI (agy) and Gemini CLI are distinct hosts. A test of one does not prove the other.

Names are exact: `todos-update` loads one skill, and a near miss loads nothing.

## Stack invocations

Several invocations in one message compound left to right in the order you wrote them. You can stack a stance with a workflow skill or combine compatible workflows on one line, for example `/dstack-core:autopilot /dstack-core:askme` in Claude Code (`/skill:autopilot /skill:askme` in omp), while keeping each skill's approval and authority boundaries intact.

## Match by trigger

A matching description makes a model-invoked skill eligible. Eligibility is not selection and grants no authority. A trigger phrase such as `Use when` may prompt selection, but the route checker only looks for such a phrase in descriptions the model can use; it cannot guarantee the model selects the skill. Name the skill yourself when you need a specific procedure.

The exception is a user-only skill whose frontmatter sets `disable-model-invocation: true`, for example `commit-push-current`: it requires explicit invocation by name. Neither a match nor an invocation alone grants publication authority.

## Pass arguments

Words after the invocation pass through to the skill, including file references. Two shapes:

```text
/dstack-core:unslop @skills/
```

```text
/dstack-core:unslop clean this draft local://skill-foundry-plan.md
```

Point the skill at the material and state the job in the same line.

Both use `dstack-core`; the Hermes `humanizer-plain` example above requires the optional `dstack-writing` plugin. See [installation choices](../../README.md#installation).

A stack reference passes as words after invocation. `PR Stack 42 in OWNER/REPO` and `stack:42` in a verified repository are deliberate stack requests, and naming one PR does not expand it. Recognition grants no authority to comment, push, or merge. A named stack sets scope only (`PR Stack 42` / `stack:42`; stack 42 is not PR 42; the selector accepts `--stack https://github.com/OWNER/REPO/stack/N` or `--repo OWNER/REPO --stack N`). Scope is not eligibility (draft and trust gates still apply), not check evidence, and not queue membership; queue simulation is optional local rehearsal, and a queue or train does not prove merged. Only explicitly user-invoked gate-and-merge with separate per-operation human approval may enqueue, merge, dequeue or enable auto-merge, with read-back ([merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue); [stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), checked 2026-12-18).

## Choose between overlapping skills

When you cannot tell which skill fits at all, ask `dstack-guide` with your situation (`/dstack-core:dstack-guide` in Claude Code, `$dstack-guide` in Codex): it names one route, what each step does, and what must exist first, and it runs none of it.

Most descriptions end with a `Not for ...` clause that names the narrower skill. Read it and reach for the narrower one.

`todos-update` resyncs a task list that drifted from the tree. `todos-enhance` sharpens tasks that read as vague headings. Each names the other as out of scope, so a stale list calls for the first and a coarse list calls for the second.

## Prove a gap

When no skill fits, run `retro` in skill-gap mode. It names the owning skill or writes a missing-skill brief that proves the gap. It never invokes the match; you decide what to do with the answer.

## Install plugins and skills

In Claude Code, install plugins from the `dstack` marketplace added from repository `gosuda/The-Dalcom-Skills`:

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

Recorded `gh skill install` examples use `--agent` values including `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, and `antigravity`.

Prefer this when one trigger is all you need from a large plugin.

Any claim about harness behavior beyond this page needs a check against [`distribution-surfaces`](../specs/distribution-surfaces.md), which carries tiered, dated evidence for each surface.
