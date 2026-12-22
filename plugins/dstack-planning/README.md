# DStack Planning

DStack workflows for shaping intent into approved plans, specs, and task lists.

21 skills, category Productivity. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-planning@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-planning@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-planning@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-planning --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-planning --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-planning@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-planning/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-planning:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-planning:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| bakeoff | Use when choosing well needs developing competing solutions or artifact implementations (`fidelity: artifact`) to a defined brief beyond their current form. |
| compile-3d-workflow | Use when the user asks for direction and a compilable 3D workflow from an interview. |
| council | Use when the user asks for a council, second opinions, or parallel investigation. |
| cross-critique | Use when independent proposals on a contested decision need cross-critique before choosing, reusing the original authors. |
| decision-rationale-gaps | Use when a current decision needs pressure-testing until the rationale is clear to a skeptic. |
| define-goalstate | Use when the user wants the finished-system contract for a piece of work: behavior, protocols, allowed, forbidden, and impossible states with a state-space proof. |
| design-gate-brainstorming | Use when creative work is requested with no approved design, or a raw idea or repository must be developed into an approved design document. |
| frame-product-idea | Use when a vague or ambitious product idea needs framing into a right-sized requirements-only plan before implementation. |
| freeform-graph-design | Use when a user wants a looser conceptual graph for exploratory work. |
| from-perspective | Use when an answer is wanted from one named seat only: breaking, business, career, codebase, human, impact, innovation, moat, rent-seeking, skeptic, or stability. |
| graph-backbone | Use when defining, revising, or gate-replanning the project structural backbone in project-root graph.yaml. |
| gut-check | Use when a user asks for a gut-check on a decision or action, or asks whether enough is known to proceed. |
| influence-and-negotiation | Use when the user invokes /influence-and-negotiation to prepare for, respond in, or debrief an agreement-seeking interaction. |
| let-fate-decide | Use when the user says let fate decide, YOLO, dealer choice, surprise me, whatever, or delegates a vague choice in a casual or playful tone, or when you are about to pick arbitrarily between valid options. |
| minimap | Use when the user needs a compact read-only current-work view from Git state, recorded test evidence, and optional graph.yaml. |
| possible-worlds | Use when a design dispute has at least two live interpretations and the caller wants worlds made explicit or a plain-language recommendation. |
| prism | Use when one reviewer angle is insufficient because failure modes are heterogeneous, a claim needs cross-lens pressure before shipping, or a direction seems tunnel-visioned or inherited. |
| punishing-practices | Use when a workflow, plan, diff, or completed work cycle must be checked for practices that punish the project later. |
| sharpen | Use when a task or prompt needs to become deeper rather than bigger by adding domain-expert practices, rawer primary sources, concrete methods, and independent verification before rewriting the prompt. |
| state-machine-workflow | Use when work has distinct modes and the user wants states, events, guards, outcomes, illegal transitions, not a prose todo list. |
| taste-audit | Use when asking "overkill?", "elegant?", "taste audit", "audit this for taste", or "taste-test this", or setting a taste register. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
