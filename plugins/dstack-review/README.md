# DStack Review

DStack workflows for reviewing diffs, branches, and implementations against their specs.

6 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-review@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-review@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-review@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-review --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-review --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-review@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-review/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-review:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-review:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| interrogate | Use when asked to "interrogate" or run an adversarial multi-model review of a supplied code artifact, where only findings proven by a run survive. |
| no-hide | Use when the user asks to detect clever-concealment patterns that obscure real code structure. |
| perspective-complete-review | Use when one named review viewpoint must run fix cycles until a fresh reviewer finds nothing. |
| pr-impact-quiz | Use when the user invokes this skill to generate targeted questions proving the author understands the change's codebase effect, including one layer of an explicit GitHub stack. |
| show-review | Use when the user wants a per-finding visual walk through a diff, PR, MR, or one layer of an explicit GitHub stack (stacked PRs / PR Stack). |
| visual-diff-review | Use when asked to review a diff, one layer of an explicit GitHub stack (stacked PRs / PR Stack), as a 7-section visual page, a risk-first PR canvas or localhost HTML review, or a zoomable PR walkthrough map. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
