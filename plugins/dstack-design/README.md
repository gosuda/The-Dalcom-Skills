# DStack Design

DStack workflows for interface design, prototypes, and visual fidelity.

9 skills, category Design. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-design@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-design@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-design@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-design --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-design --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-design@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-design/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-design:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-design:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| accessibility-engineering | Use when auditing an existing web interface for WCAG 2.2 AA conformance, triaging accessibility findings, or remediating keyboard, screen-reader, contrast, and focus violations. |
| final-grain | Use when asked to push an already-working artifact to finished composition, texture, and feel. |
| fixed-view-visual-benchmark | Use when a visual needs repeatable fixed-view rendering and independent rubric scoring. |
| frontend-fidelity-rebuild | Use when an authorized reference surface needs a clean-room frontend reconstruction across static, motion, and responsive fidelity. |
| frontend-ui-engineering | Use when asked to build or modify production-quality components, layouts, state, and pages with WCAG 2.1 AA and real content. |
| prototype | Use when committing the wrong product answer would be expensive to unwind and a cheap sketch cannot settle how it should work, feel, or read. |
| thumbnail-accuracy-scorecard | Use when thumbnail concepts need real-size, accuracy-first scoring without misleading claims. |
| ui-animation | Use when the user invokes /ui-animation to build spring, easing, gesture, and choreographed animations with correct physics and reduced-motion support. |
| ui-design | Use when starting UI work, defining palettes or tokens, fixing AI-generic UI, or persisting a design system to DESIGN.md (modes: implement, persist). |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
