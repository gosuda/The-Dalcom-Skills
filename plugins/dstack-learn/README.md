# DStack Learn

DStack workflows for teaching, explaining, and onboarding.

9 skills, category Productivity. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-learn@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-learn@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-learn@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-learn --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-learn --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-learn@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-learn/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-learn:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-learn:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| capstone | Use when the learner is ready to apply cleared concepts in a real project. |
| explain-concept | Use when a concept needs making clear rather than practising: explain simply, why does this exist, draw it, or simplify for a beginner. |
| explainer-artifact | Use when asked to create an explainer document for a concept, diff, idea, or work recap. |
| learn-foundational | Use when the operator asks to learn foundational engineering principles, domain know-how, or real entropy-reduction mechanics from an active session, diff, or pull request from first principles, or invokes learn-foundational, learn-me, or learn-human-from-session. |
| map-corpus | Use when the user points to a study-material folder and asks to make it teachable. |
| onboard | Use when the user asks for onboarding, orientation, a repository tour, or where to start. |
| reframe | Use when a user wants the established expert terms for what they are building, analogies from neighboring fields that solved the same shape of problem, and their description rewritten with verified citations. |
| teach | Use when the user wants a course, a learning workspace, or ongoing teaching across sessions, with cited lessons and retention-gated advancement. |
| wait-what | Use when the user says "wait, what", "the explanation is unclear", "say that again", rejects an explanation or framing, or asks to restate the last response in plain language. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
