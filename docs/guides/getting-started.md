# Getting started

Install the base plugins, confirm the install, and run `dstack-guide` as your first skill. It recommends a route for your situation and runs none of it.

## Install the plugins

In Claude Code, add the `dstack` marketplace from repository `gosuda/The-Dalcom-Skills`, then install `dstack-core` followed by `dstack-code`. These two form the base engineering set:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-code@dstack
```

In Codex, register the marketplace and add the plugins:

```shell
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-core@dstack
codex plugin add dstack-code@dstack
```

In Devin, install the repository root once; its meta-plugin includes every plugin module:

```shell
devin plugins install gosuda/The-Dalcom-Skills --yes
```

For specialized workflows, in Claude Code install the companion plugins `dstack-planning`, `dstack-run`, and `dstack-knowledge`:

```shell
claude plugin install dstack-planning@dstack
claude plugin install dstack-run@dstack
claude plugin install dstack-knowledge@dstack
```

In Devin, the repository-root install above already includes those companion modules.

## Confirm the install

List your installed plugins. On Claude Code the command is `claude plugin list`. The dated run in [`install-proof`](../specs/install-proof.md) shows what one installation returned; it does not prove your current install or a shared prompt-loading mechanism. Check your own list and follow a route from the guide.

## Run one skill

Type a skill invocation with a request after it:

```text
/dstack-core:dstack-guide I want to add a feature to this repository. Where do I start?
```

That is the Claude Code and Devin spelling; in Codex type `$dstack-guide` and the same request.

`dstack-guide` maps your situation to the skills that fit it, the order to run them in, and what to have ready, so it is the right first run when you do not know which skill to use. Check the prerequisites for the first recommended step, then pick that step to run.

## Next steps

[Using skills](using-skills.md) covers the mechanics: stacking invocations, passing files, and choosing between overlapping skills. [Workflows](workflows.md) shows chains of skills for common jobs.
