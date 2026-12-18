# DStack Testing

DStack workflows for tests, properties, mutation, and behavioral verification.

6 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-testing@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-testing@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-testing@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-testing --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-testing --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-testing@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-testing/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-testing:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-testing:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| browser-testing | Use when building, debugging, or verifying browser or Electron UI behavior with live before-and-after evidence, or running browser tests for PR- or branch-affected pages. |
| e2e | Use when user journeys must be proven end to end through the real running system, by authoring, running, or repairing e2e tests or by verifying a finished feature through its real entry point. |
| gui-testing | Use when testing a native desktop application window through AT-SPI2, AXUIElement or Windows UI Automation with real keyboard or pointer input and persisted-state checks. |
| run-smoke-tests | Use when asked to run smoke tests or verify a local build, applying only minimal unblocking fixes. |
| tests-advanced | Use when a test needs metamorphic relations, a differential comparison, seeded simulation, TLA+ or Alloy modeling, a reusable formal check, open-loop load, real fault injection, exploratory testing, a quick critical-path check, one-off CLI reproduction or profiling, or repeated LLM evals. |
| tui-testing | Use when testing a terminal UI over a PTY with pinned TERM, color, locale and size, parsed screen cells, raw ANSI negotiation bytes, application-state checks and process cleanup. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
