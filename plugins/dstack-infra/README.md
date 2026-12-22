# DStack Infra

DStack workflows for CI, deployment, observability, cost, and infrastructure tooling.

7 skills, category Infrastructure. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-infra@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-infra@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-infra@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-infra --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-infra --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-infra@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-infra/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-infra:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-infra:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| ci-cd | Use when setting up or modifying CI/CD pipelines, quality gates, test runners, or deployment pipeline configuration through workflow files, built minimal, fast, and inside a time budget by default. |
| environment-contract-audit | Use when environment-dependent code, templates, or deployment configuration changes, or when runtime configuration is missing. |
| observability | Use when adding telemetry, setting up observability, reviewing alerts, instrumenting a production feature as it ships, or adding the telemetry needed to diagnose a production issue that current signals cannot explain. |
| release-and-deploy | Use when shipping a merged or ready change to running users: release gating, publishing or deploying through the repository mechanism, live verification of the destination, and rollback. |
| shell-gate-authoring | Use when writing or checking shell and just recipes for builds, tests, lint, formatting, config, generated files, corpus rejects, shards, background jobs and gate ledgers. |
| terraform-style-check | Use when writing, reviewing, or generating Terraform HCL that must pass fmt and validate. |
| trace-forensics | Use when one failed or slow request must be explained by ordering its spans, logs, and events across services. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
