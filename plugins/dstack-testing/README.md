# DStack Testing

DStack workflows for tests, properties, mutation, and behavioral verification.

15 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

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
| agent-evals | Use when an LLM feature, prompt, skill, or tool-using agent needs an eval: a task set with graders, run over repeated trials, that says whether a change helped or broke something. |
| browser-testing | Use when building, debugging, or verifying browser or Electron UI behavior with live before-and-after evidence, or running browser tests for PR- or branch-affected pages. |
| chaos-testing | Use when a running system must show that it withstands real faults (a killed process, a lost dependency, latency, a full disk) through a chaos experiment against a steady-state hypothesis on a local or disposable environment. |
| control-cli | Use when asked to reproduce, profile, or verify CLI/TUI behavior. |
| differential-testing | Use when one implementation must be checked against a reference (an older version, a port, an upstream tool, a second engine) by running both over a corpus and classifying every difference. |
| e2e | Use when user journeys must be proven end to end through the real running system, by authoring, running, or repairing e2e tests or by verifying a finished feature through its real entry point. |
| e2e-light | Use when a change needs a fast near-end-to-end check and full e2e discipline costs more than the answer is worth. |
| exploratory-testing | Use when a feature or build needs an unscripted search for defects under a charter: explore a target with chosen techniques to discover a named kind of problem, in one bounded session with notes and reproduced findings. |
| formal-verification-skill | Use when code needs a reusable project local skill that states one property over a stated scope and checks it with a model checker, prover, or code verifier plus a rerun record. |
| lighter-checks | Use when verification is looping, would re-run untouched code, or duplicates an established proof. |
| load-testing | Use when a service must show how it behaves under load: its latency percentiles and error rate at a target arrival rate, the rate where it stops meeting its bar, or its behavior under a spike or a long soak, measured open-loop on a local or disposable target. |
| metamorphic-testing | Use when code has no practical expected output to check against (search and ranking, numeric and scientific code, compilers) and needs metamorphic relations that tie the outputs of related inputs together. |
| run-smoke-tests | Use when asked to run smoke tests or verify a local build, applying only minimal unblocking fixes. |
| simulation-testing | Use when a concurrent, distributed, or stateful system needs deterministic simulation testing: the whole system run on one seed with time, network, storage, and scheduling simulated, faults injected from that seed, and invariants checked on every step. |
| writing-tla-plus-specs | Use when a protocol, concurrent algorithm, or design needs a model-checked TLA+ or Alloy spec, split into modules that check inside a complexity and compute budget, or a TLC or Apalache trace needs reading. |

## Workflows

[docs/guides/workflows.md](../../docs/guides/workflows.md) shows how these skills chain with the rest of the tree.
