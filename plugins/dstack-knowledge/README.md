# DStack Knowledge

DStack workflows for memory, session continuity, decision records, and retrospectives.

5 skills, category Productivity. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-knowledge@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-knowledge@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-knowledge@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-knowledge --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-knowledge --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-knowledge@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-knowledge/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-knowledge:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-knowledge:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| memories | Save durable memories from user statements or session history, and audit or clean stale, orphaned, or duplicate memories. |
| mutual-sync | Use when the user and agent may hold different pictures of current state after a gap, sync request, or exposed stale claim. |
| riffrec-feedback-analysis | Use when a Riffrec capture or other screen, voice, or notes artifact needs interpretation into bug or requirements evidence. |
| weekly-review | Use when asked to summarize authored work over the last week or a named date range, commit range, or branch. |
| work-records-summary | Use when the user asks to discover, group, and summarize work records across multiple systems for a given period or project. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
