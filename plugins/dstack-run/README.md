# DStack Run

DStack workflows for executing plans, orchestrating subagents, and bounded autonomous loops.

18 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-run@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-run@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-run@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-run --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-run --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-run@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-run/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-run:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-run:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| append-run-log | Use when a completed agent run must be recorded as durable, queryable evidence. |
| cybernetic-loop | Use when the caller supplies a falsifiable out-of-happy-path invariant and a finite budget. |
| diagnose-loop-health | Use when a configured loop misbehaves, produces unexpected results, or its setup soundness is questioned. |
| diamond-task | Use when one issue or PR is too large for a worker and partitions into disjoint write sets. |
| enforce-workflow-constraints | Use when any bounded workflow starts or reaches an action, path, proposal, or merge boundary. |
| feedback-sweep | Use when asked to /feedback-sweep [setup\|reconfigure] [mode:non-interactive]. |
| figure-it-out | Use when non-trivial work should run a matched playbook to verified real-surface completion, or a bespoke workflow when none fits. |
| goal-prompt-drafting | Use when asked to draft copy-ready /goal objectives for long-running agents. |
| guardrail-carve-run | Use when a task contains guardrail-adjacent material (stealth, scraping, privacy, IP, policy, security), mixes reversible work with irreversible or sensitive work, or the user says "autobahn this". |
| implement-spec | Use when a ticket DAG from a complete specification needs parallel execution into a verified integration branch, with an optional green draft pull request or merge request when the initial request explicitly asks for publication. |
| partition-scopes-to-subagents | Use when asked to partition non-overlapping scopes across subagents and drive each to completion. |
| schedule-dependency-waves | Use when work units carrying declared dependencies must be ordered into execution waves before any dispatch, including detecting a dependency cycle. |
| scheduler | Use when asked to set, list, pause, update, or delete a reminder or local task that fires at a confirmed time or interval. |
| show-me-your-work | Use when the user invokes it to append a structured decision record to an append-only TSV log, ending with an Attention section for reviewers. |
| size-the-run | Use when a run could be over- or under-powered, before dispatching a subagent, or the user asks how hard to think about a task. |
| watch-for | Use when monitoring a file, log, endpoint, or artifact for drift or errors, or polling a target until a predicate holds. |
| watch-for-structured | Use when the user wants to classify a target state and page an on-call API when triggered. |
| wizard | Use when a human must perform steps only they can, such as provisioning infrastructure, entering credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
