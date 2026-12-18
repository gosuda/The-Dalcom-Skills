# The Dalcom Skills (dstack)

Find the next step for a coding task without memorizing skill names. Dstack is a set of skills for coding agents (Claude Code, Codex, Cursor, Grok, Kimi Code, Hermes Agent, Antigravity, omp, and Devin), each handling one kind of task, such as reviewing a bounded change or fixing a red PR.

Each skill is a `SKILL.md` file authored once under `plugins/<plugin>/skills/<slug>/` in this
repository; per-agent manifests point to that tree, so the repository holds no second authored copy.
Changing the authored file does not by itself change an already-installed copy: reinstall or refresh
through that agent's flow under [Installation](#installation) to update an installed copy.

328 skills in 20 plugins.

- **Start** Install `dstack-core` and `dstack-code`.
- **Route** `dstack-guide` recommends one route and runs none of it.
- **Add** Install the plugin first when a skill lives outside the base plugins.

Illustrative example, not a transcript:

```text
/dstack-core:dstack-guide CI is red on my PR. Diagnose the failure and propose a repair plan without making edits.
# Needs: the PR identifier, check name, status, and run ID or URL.
# Next: /dstack-core:ci-fix classify (read-only).
# Result: if classify runs with the required forge access, a diagnosis and repair plan; nothing is pushed or edited.
```

Contents: [Install](#install) · [Quick start](#quick-start) · [Features](#features) · [Usage](#usage) · [Installation](#installation) · [Plugins](#plugins) · [Output styles](#output-styles) · [Documentation](#documentation) · [Development](#development) · [Contributing](#contributing) · [License](#license)

## Install

For one agent, start with Claude Code and install the base plugins by hand:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-code@dstack
```

Run `claude plugin list` to verify; both entries should show enabled. The output below is a dated example recorded at version 2.2.5, not a claim about your installed version:

```text
❯ dstack-code@dstack
  Version: 2.2.5
  Scope: user
  Status: ✔ enabled

❯ dstack-core@dstack
  Version: 2.2.5
  Scope: user
  Status: ✔ enabled
```

To install the base plugins for other CLI agents, see the manual steps and scripted install under [Installation](#installation). Pick a skill from the [skill index](docs/specs/skill-index.md); install its plugin first when it lives outside the two base plugins (`claude plugin install <plugin>@dstack`).

## Quick start

With the base plugins installed, ask the router skill where to begin:

```text
/dstack-core:dstack-guide I want to add a feature to this repository. Where do I start?
```

The expected result is a recommendation of which skills to use, in which order, what each step does, and what must exist first; you run each step yourself.

## Features

### Why use it

- Skills are organized by working domain, so you can start from the domain that matches the task instead of scanning the whole catalog.
- One authored tree serves nine agents through manifests in this repository, so you change one source and refresh each installed copy when it should update.
- Skills ship as reviewable Markdown with named triggers, so you can read what a workflow will do before you run it.
- dstack-core adds six output styles and one MCP server (repomix).
- Review skills cover different scopes: `reviews` assesses a single change, `plan-review` assesses a plan, and `parallel-review` reviews multiple issues, PRs, or MRs.

## Usage

Invoke a skill by name in the form your agent uses:

```text
/dstack-core:dstack-guide CI is red on my PR
```

| Agent | Invocation shape | Example |
|---|---|---|
| Claude Code | `/<plugin>:<slug>` | `/dstack-core:dstack-guide` |
| Codex | `$<slug>` | `$dstack-guide` |
| Cursor | `/` then pick the skill by name | `/dstack-guide` |
| Hermes Agent | `<plugin>:<slug>` | `dstack-core:dstack-guide` |
| omp | `/skill:<slug>` | `/skill:dstack-guide` |
| Devin | `/<plugin>:<slug>` | `/dstack-core:dstack-guide` |
| Antigravity | `/` then pick the skill by name | `/dstack-guide` |

Grok and Kimi use the same authored `SKILL.md` tree; use each agent's own invocation form. Skill
names are exact: a near miss loads nothing. A model-invoked skill may load automatically when your
request matches the trigger sentence in its `description` field, but that match does not guarantee
that the agent selects it. A skill with `disable-model-invocation: true` requires explicit
invocation.

## Installation

Every surface installs from this repository; the manifests live at the repository root and at
`plugins/<plugin>/.<agent>-plugin/plugin.json`. The evidence for each surface is in
[docs/specs/distribution-surfaces.md](docs/specs/distribution-surfaces.md), and recorded install runs
are in [docs/specs/install-proof.md](docs/specs/install-proof.md).

### Claude Code

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-code@dstack
```

`claude plugin install <plugin>@dstack` adds any other plugin module, for example
`dstack-planning`, `dstack-run`, or `dstack-knowledge`.

### Codex

```shell
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-core@dstack
codex plugin add dstack-code@dstack
```

Codex resolves the plugin list from `.claude-plugin/marketplace.json` (the generated
`.codex-plugin/marketplace.json` is a forward-compatible copy); each plugin's own
`.codex-plugin/plugin.json` is what Codex loads first, including the core MCP configuration path.

### Cursor

```shell
cursor-agent plugin marketplace add github.com/gosuda/The-Dalcom-Skills
```

The Cursor marketplace file is `.cursor-plugin/marketplace.json`. Install plugins from the
marketplace in the Cursor plugin UI.

### Grok

```shell
grok plugin marketplace add gosuda/The-Dalcom-Skills
grok plugin install gosuda/The-Dalcom-Skills#plugins/dstack-core
```

The `#plugins/<plugin>` suffix selects one plugin subdirectory; repeat the install command for each
plugin you want.

### Kimi Code

Kimi reads a marketplace registry from a local clone and requires absolute paths:

```shell
git clone https://github.com/gosuda/The-Dalcom-Skills.git
```

```text
/plugins marketplace /absolute/path/to/dstack-skills/.kimi-plugin/marketplace.json
/plugins install /absolute/path/to/dstack-skills/plugins/dstack-core
```

`/absolute/path/to/dstack-skills` in the commands above is a placeholder; replace it with the actual directory where you cloned this repository.

### Hermes Agent

Each plugin is also a native Hermes plugin; install the modules you want straight from their
subdirectories:

```shell
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-core --enable
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-writing --enable
```

Hermes loads their skills as `<plugin>:<slug>` entries. Its install-time scanner reads every Markdown
file as if it were executable, so `dstack-native` scans as dangerous on its security teaching examples
and cannot be installed into Hermes; take its skills through `gh skill install` instead.

### Antigravity

```shell
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
```

### omp

```shell
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-core@dstack
omp plugin install dstack-code@dstack
```

omp reads `.omp-plugin/marketplace.json` and each plugin's `.omp-plugin/plugin.json`, which carries the
core MCP configuration path. Inside a session, `/marketplace add` and `/marketplace install` take the
same arguments; run `/reload-plugins` or start a new session to load the new skills.

### Devin

The repository root is a native Devin meta-plugin. Install it once to install all 20 plugin modules
and every skill:

```shell
devin plugins install gosuda/The-Dalcom-Skills --yes
```

The install is recorded in the personal Devin plugin manifest by default, so the same plugins load in
cloud sessions. In the web app, open Customize, then the Plugins tab, choose Add plugin and From
repository, then enter `gosuda/The-Dalcom-Skills` with no subdirectory. To install one module instead,
use the `plugins/<plugin>` subdirectory.

### Scripted install for seven CLIs

Install the base plugins in each supported CLI agent found on your `PATH` with one command. These commands pipe a remote script into your shell; review the script before running it. Grok asks you to trust a plugin, so the script passes `--trust`; Hermes and omp receive `--force` because you chose to run it. Cursor and Kimi Code need the manual steps above. On Linux and macOS:

```shell
curl -fsSL https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.sh | bash
```

On Windows, in PowerShell:

```powershell
irm https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.ps1 | iex
```

These commands run the script on `main`. To pin the script, replace `main` in the URL with a commit SHA.

As an optional alternative to the manual steps above, the script selects from `claude`, `codex`, `omp`, `grok`, `agy`, `hermes`, and `devin`. Without
`DSTACK_AGENTS`, it uses those found on your `PATH`; with `DSTACK_AGENTS`, each named agent must be
supported and on `PATH`. By default it installs `dstack-core` and `dstack-code` in each selected
agent, and `DSTACK_PLUGINS` overrides that plugin list. For `claude`, `codex`, and `omp` it adds the
marketplace first and ignores a failure from that add, then runs the agent's install command for
each plugin. For Grok it checks `grok plugin list` for the entry
`: <plugin> [git: https://github.com/gosuda/The-Dalcom-Skills]`, updates the plugin when that entry
matches, and otherwise installs it with `--trust`. For Devin it installs each selected plugin from
`plugins/<plugin>`, not the repository root described under [Devin](#devin). Set
`DSTACK_PLUGINS` and `DSTACK_AGENTS` to choose plugins and agents:

```shell
curl -fsSL https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.sh | DSTACK_PLUGINS="dstack-core dstack-code dstack-planning" DSTACK_AGENTS="claude omp" bash
```

```powershell
$env:DSTACK_PLUGINS = 'dstack-core dstack-code dstack-planning'; $env:DSTACK_AGENTS = 'claude omp'; irm https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.ps1 | iex
```

### One skill with gh skill

The GitHub CLI's `gh skill` installs a single skill for many agents. Passing the exact path skips a
full tree traversal:

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-core/skills/dstack-guide \
  --agent claude-code --scope user
```

Supported `--agent` values include `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, and `antigravity`;
`gh skill install --help` lists the full set.

## Plugins

| Plugin | Category | Plugin | Category |
|---|---|---|---|
| dstack-core | Coding | dstack-knowledge | Productivity |
| dstack-planning | Productivity | dstack-learn | Productivity |
| dstack-code | Coding | dstack-skills | Productivity |
| dstack-review | Coding | dstack-writing | Writing |
| dstack-testing | Coding | dstack-design | Design |
| dstack-git | Coding | dstack-typescript | Coding |
| dstack-run | Coding | dstack-native | Coding |
| dstack-infra | Infrastructure | dstack-rust | Coding |
| dstack-security | Security | dstack-performance | Coding |
| dstack-research | Research | dstack-marketing | Marketing |

`catalog/plugins.json` is the single record of plugin identity: it holds each plugin's name, description, category,
and tags, and every manifest and registry is generated from it. Every plugin manifest and every
marketplace entry the harnesses read ships at one `releaseVersion`, currently 2.2.16, held in
`catalog/plugins.json`; the `"2"` at the top of `.kimi-plugin/marketplace.json`
is the registry schema version, not the release. The inert `.codex-plugin/marketplace.json`
forward-compat copy carries no per-entry version; Codex reads `.claude-plugin/marketplace.json`.

The largest plugins are `dstack-core` at 91, `dstack-code` at 44, and `dstack-marketing` at 26.

## Output styles

The six output styles in `dstack-core` shape how the agent communicates. Their source files declare
the names `DStack`, `AxiomMode`, `Builder`, `Duet`, `Linus`, and `Eval` (in `benchmark.md`).
Use the exact name your installed client lists. For example, the local Claude CLI plugin validator
listed `dstack-core:Eval` and `dstack-core:builder` (lowercase `b`). In Claude Code, switch styles
through `/config` or set `outputStyle` in `settings.json`. Every style embeds a byte-identical copy of `system-prompt-baseline.md`;
`scripts/sync-baseline.py` owns that copy.

## Documentation

- [Getting started](docs/guides/getting-started.md): install the base plugins and run one skill.
- [Using skills](docs/guides/using-skills.md): invocation forms, stacking, and choosing between overlapping skills.
- [Workflows](docs/guides/workflows.md): skill chains mined from real sessions.
- [Skill index](docs/specs/skill-index.md): every skill with its trigger sentence.
- [Distribution surfaces](docs/specs/distribution-surfaces.md): what each agent requires and the evidence behind it.
- Methodology: [dstack](https://github.com/gosuda/dstack); project site: [outlinedriven.github.io](https://outlinedriven.github.io).

## Development

There is no package manager for the skills in this repository. Most authored scripts use Node ESM built-ins or the Python standard library; running the gates requires external tools on your machine, such as Node.js, Python 3, `just`, and `prek`, and `just validate-skills` also requires the GitHub CLI (`gh`). The separate MCP probe (`just check-mcp`) needs the pinned `repomix` MCP server from npm (`repomix@1.19.0` in `dstack-core`'s `mcp.json`).

```shell
just              # list tasks
just render       # regenerate skill manifests, plugin manifests, registries, skill index, and the doctrine cascade
just check        # every gate
just verify       # every gate plus Agent Skills validation
```

`just check` runs the pre-commit hooks through `prek run --all-files`. `just check-mcp` runs the live MCP handshake probe separately; it needs the pinned `repomix` server from `dstack-core`'s `mcp.json` to be available, and the offline self-test does not replace the live probe. CI runs `just check`, then `node scripts/check-mcp-handshake.mjs`, `git diff --check`, and `git diff --exit-code`. `just verify` adds `validate-skills` to `just check`; it does not replace the separate MCP probe or the CI git diff checks.

`.pre-commit-config.yaml` is the gate list. [docs/specs/gates.md](docs/specs/gates.md) explains what each generator
writes, what each gate proves, and how to read a failure.

### Contributing

Maintainer workflow lives in [CONTRIBUTING.md](CONTRIBUTING.md): how to publish, run gates, and
change skills. Agent-behavior rules live in [AGENTS.md](AGENTS.md).

## License

Apache License 2.0; see [LICENSE](LICENSE). Third-party attribution is in
[licenses/NOTICE](licenses/NOTICE).

Issues: https://github.com/gosuda/The-Dalcom-Skills/issues
