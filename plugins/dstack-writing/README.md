# DStack Writing

DStack workflows for documentation, editorial prose, and copy.

11 skills, category Writing. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-writing@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-writing@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-writing@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-writing --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-writing --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-writing@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-writing/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-writing:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-writing:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| articulate | Use when the user knows what they mean but cannot express it completely or clearly. |
| copywriting | Use when asked to write or fix product/marketing copy, landing pages, UI strings, brand voice, AI tells, an end-of-article CTA, or a hook/lede. |
| docs-update | Use when documentation has drifted from code changes and the user asks to synchronize it. |
| docs-writing | Use when asked to write, restructure, or audit documentation with Diataxis types, or to draft a feature docs page or diagram source. |
| good-readme | Use when the user asks to create, rewrite, review, or polish an open-source README. |
| humanizer-plain | Use when prose in English, Korean (기계 문체, 번역투, 행정 문체), or French needs rewriting into plain, clear, natural language while keeping meaning, facts, and register intact. |
| humanizer-ste | Use when rewriting technical English or Korean procedures, runbooks, manuals, or operating guides (절차서, 운영 지침, 매뉴얼, 장애 대응 문서) toward ASD-STE100 Simplified Technical English or controlled Korean: short sentences, one instruction per step, conditions before actions, unified terms, and warnings before risky steps. |
| proof | Use when asked to publish, read, comment on, suggest to, or pull a Proof collaborative markdown document. |
| reorder | Use when asked to reorder a drifted listing under one stated principle, moving items only and rewording nothing. |
| rewrite-clean-v0 | Use when a document or file has been edited piecemeal and needs rewriting as a clean first version, without leftover scaffolding, stale changes, or duplicate notes. |
| rhythmic-taste | Use when the user says "give this rhythm", "vary the structure", or "the sections all read the same". |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
