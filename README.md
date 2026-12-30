# DStack

You decide what a good fix looks like.

An opinionated software factory for coding agents. Give it a change and tell it what must stay true. See the difference on your own input.

Describe the change in your own words, or name `autopilot` for the full delivery check. [Try a local fix.](#quick-start)

Start with a file that must remove repeats without changing who came first: `filter.sh` reads lines and should print each distinct line once, in first-seen order.

```shell
scratch_dir=$(mktemp -d) && cd "$scratch_dir" &&
  printf 'LC_ALL=C sort -u\n' > filter.sh &&
  printf 'beta\nalpha\nbeta\n' | sh filter.sh
```

This prints alpha then beta. It has no repeats so a duplicate-only check passes it, and sort -u is the rejected answer because beta came first in the input.

```text
/dstack-core:autopilot Fix filter.sh. Remove repeats in first-seen order, including one empty line. Change only filter.sh. Do not commit or publish.
```

The same input then prints beta then alpha. An input with empty lines keeps exactly one of them, at its first position. See [First change](docs/guides/first-change.md) and [Invoke skills](docs/guides/invoke-skills.md). The spelling shown is the Claude Code and Devin form while other agents spell the same invocation differently.

322 skills in 20 plugins.

Contents: [Install](#install) · [Quick start](#quick-start) · [Features](#features) · [Usage](#usage) · [Installation](#installation) · [Plugins](#plugins) · [Output styles](#output-styles) · [Documentation](#documentation) · [Development](#development) · [Contributing](#contributing) · [License](#license)

## Install

For one agent, start with Claude Code and install the base plugins by hand:

```shell
claude plugin marketplace add gosuda/The-Dalcom-Skills
claude plugin install dstack-core@dstack
claude plugin install dstack-code@dstack
```

Run `claude plugin list` to verify; both entries should show enabled. The output below is a dated example recorded on 2026-12-18 at version 3.0.0, not a claim about your installed version:

```text
❯ dstack-code@dstack
  Version: 3.0.0
  Scope: user
  Status: ✔ enabled

❯ dstack-core@dstack
  Version: 3.0.0
  Scope: user
  Status: ✔ enabled
```

To install the base plugins for other CLI agents, see the manual steps and scripted install under [Installation](#installation). Pick a skill from the [skill index](docs/specs/skill-index.md); install its plugin first when it lives outside the two base plugins (`claude plugin install <plugin>@dstack`).

## Quick start

Say what should change and what must still work. For example, "Fix `filter.sh`. Keep the first occurrence of each line, including an empty line. Change only that file." The agent can select `autopilot` from that request alone. When implementation is explicit but the contract is not decision-complete, `autopilot` launches `autoplan` first and executes only the exact plan version that was reviewed and approved. See [First change](docs/guides/first-change.md) for the checks.

```text
/dstack-core:autopilot Fix filter.sh. Remove repeats in first-seen order, including one empty line. Change only filter.sh. Do not commit or publish.
```

Restoring a named failing check alone selects grill-core. A plain imperative stating a new result, or explicitly requesting full delivery of a named failing check, selects autopilot. An observed edit is not verified completion: without an isolated read-only reviewer the review is not run and the final verdict is blocked even when the edit is visible. When you do not know where to start, `dstack-guide` recommends a route and runs none of it.

## Features

### Why use it

- Skills are organized by working domain, so you can start from the domain that matches the task instead of scanning the whole catalog.
- Each skill has one authored copy, `SKILL.md` under `plugins/<plugin>/skills/<slug>/`. The manifests for all nine agents point to that tree. Source changes don't update installed copies. Refresh or reinstall the plugin in each agent to get the changes.
- Skills ship as reviewable Markdown with named triggers, so you can read what a workflow will do before you run it.
- dstack-core adds six output styles and one MCP server (repomix).
- Review skills cover different scopes: `reviews` assesses a single change, `plans-review` assesses a plan, and `parallel-reviews` reviews multiple issues, PRs, or MRs.

## Usage

Invoke a skill by name in the form your agent uses:

```text
/dstack-core:autopilot Fix filter.sh. Remove repeats in first-seen order, including one empty line. Change only filter.sh. Do not commit or publish.
```

| Agent | Invocation shape | Example |
|---|---|---|
| Claude Code | `/<plugin>:<slug>` | `/dstack-core:autopilot` |
| Codex | `$<slug>` | `$autopilot` |
| Cursor | `/` then pick the skill by name | `/autopilot` |
| Hermes Agent | `<plugin>:<slug>` | `dstack-core:autopilot` |
| omp | `/skill:<slug>` | `/skill:autopilot` |
| Devin | `/<plugin>:<slug>` | `/dstack-core:autopilot` |
| Antigravity | `/` then pick the skill by name | `/autopilot` |

Grok and Kimi use the same authored `SKILL.md` tree; use each agent's own invocation form. Skill
names are exact: a near miss loads nothing. A model-invoked skill may load automatically when your
request matches the trigger sentence in its `description` field, but that match does not guarantee
that the agent selects it. A skill with `disable-model-invocation: true` requires explicit
invocation. No single slash spelling covers every client.

## Installation

Every surface installs from this repository; the manifests live at the repository root and at
`plugins/<plugin>/.<agent>-plugin/plugin.json`, except that Hermes Agent reads `plugin.yaml` and
`__init__.py` in each plugin directory. The evidence for each surface is in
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

Claude Code reserves 1% of the context window for its skill list. When the list is longer, it drops
descriptions, starting with the skills you use least, and is then less likely to choose those skills
on its own ([Claude Code documentation](https://code.claude.com/docs/en/skills#skill-descriptions-are-cut-short),
checked 2026-12-22). Install only the plugins you use, or raise the limit in `~/.claude/settings.json`:

```json
{ "skillListingBudgetFraction": 0.02 }
```

`/skill-doctor` shows what each skill costs.

### Codex

```shell
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-core@dstack
codex plugin add dstack-code@dstack
```

Codex resolves the plugin list from `.claude-plugin/marketplace.json` (the generated
`.codex-plugin/marketplace.json` is a forward-compatible copy); each plugin's own
`.codex-plugin/plugin.json` is what Codex loads first, including the core MCP configuration path.

Since version 0.176.0, Codex CLI leaves skill descriptions out of the model's skill list by default, so it
chooses a skill by name alone ([Codex documentation](https://learn.chatgpt.com/docs/build-skills), checked
2026-12-22). To bring the descriptions back, run this command and restart Codex:

```shell
codex features disable omit_skill_descriptions
```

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
and cannot be installed into Hermes (`hermes-agent` `6337f1f2`, verified 2026-10-30); take its skills
through `gh skill install` instead.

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

Install the base plugins in each supported CLI agent found on your `PATH` with one command. These commands download a remote script to a temporary file and run it only after a complete, nonempty download; review the script before running it. Grok asks you to trust a plugin, so the script passes `--trust`; Hermes and omp receive `--force` because you chose to run it. Cursor and Kimi Code need the manual steps above. On Linux and macOS:

```shell
(
  tmp="$(mktemp)" &&
    trap 'rm -f -- "$tmp"' EXIT &&
    curl -fsSL -o "$tmp" https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.sh &&
    test -s "$tmp" &&
    bash "$tmp"
)
```

On Windows, in PowerShell:

```powershell
$tmp = [System.IO.Path]::GetTempFileName()
try {
    Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.ps1' -OutFile $tmp -ErrorAction Stop
    if ((Get-Item -LiteralPath $tmp -ErrorAction Stop).Length -le 0) {
        throw 'Downloaded installer is empty.'
    }
    $script = Get-Content -LiteralPath $tmp -Raw -ErrorAction Stop
    if ([string]::IsNullOrWhiteSpace($script)) {
        throw 'Downloaded installer is empty.'
    }
    & ([scriptblock]::Create($script))
} finally {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
}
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
(
  tmp="$(mktemp)" &&
    trap 'rm -f -- "$tmp"' EXIT &&
    curl -fsSL -o "$tmp" https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.sh &&
    test -s "$tmp" &&
    DSTACK_PLUGINS="dstack-core dstack-code dstack-planning" DSTACK_AGENTS="claude omp" bash "$tmp"
)
```

```powershell
$env:DSTACK_PLUGINS = 'dstack-core dstack-code dstack-planning'
$env:DSTACK_AGENTS = 'claude omp'
$tmp = [System.IO.Path]::GetTempFileName()
try {
    Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.ps1' -OutFile $tmp -ErrorAction Stop
    if ((Get-Item -LiteralPath $tmp -ErrorAction Stop).Length -le 0) {
        throw 'Downloaded installer is empty.'
    }
    $script = Get-Content -LiteralPath $tmp -Raw -ErrorAction Stop
    if ([string]::IsNullOrWhiteSpace($script)) {
        throw 'Downloaded installer is empty.'
    }
    & ([scriptblock]::Create($script))
} finally {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
}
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
marketplace entry the harnesses read ships at one `releaseVersion`, currently 3.1.11, held in
`catalog/plugins.json`; the `"2"` at the top of `.kimi-plugin/marketplace.json`
is the registry schema version, not the release. The inert `.codex-plugin/marketplace.json`
forward-compat copy carries no per-entry version; Codex reads `.claude-plugin/marketplace.json`.

The largest plugins are `dstack-core` at 88, `dstack-code` at 44, and `dstack-marketing` at 26.

## Output styles

The six output styles in `dstack-core` shape how the agent communicates. Their source files declare
the names `DStack`, `AxiomMode`, `Builder`, `Duet`, `Linus`, and `Eval` (in `benchmark.md`).
Use the exact name your installed client lists. For example, the local Claude CLI plugin validator
listed `dstack-core:Eval` and `dstack-core:builder` (lowercase `b`). In Claude Code, switch styles
through `/config` or set `outputStyle` in `settings.json`. Every style embeds a byte-identical copy of `system-prompt-baseline.md`;
`scripts/sync-baseline.py` owns that copy.

## Documentation

- [SOUL.md](SOUL.md): what good work means and the choices we keep.
- [First change](docs/guides/first-change.md): getting started with `autopilot` on one local fix and inspecting the evidence.
- [Invoke skills](docs/guides/invoke-skills.md): covers host invocation spellings, stacking, and choosing between overlapping skills.
- [Choose work](docs/guides/choose-work.md): contrasts advice, planning, delivery, narrow repair, and opt-in maintenance.
- [Skill index](docs/specs/skill-index.md): every skill with its trigger sentence.
- [Distribution surfaces](docs/specs/distribution-surfaces.md): what each agent requires and the evidence behind it.
- Methodology: [dstack](https://github.com/gosuda/dstack); project site: [outlinedriven.github.io](https://outlinedriven.github.io).

## Development

There is no package manager for the skills in this repository. Most authored scripts use Node ESM built-ins or the Python standard library; running the gates requires external tools on your machine, such as Node.js, Python 3, `just`, and `prek`, and `just validate-skills` also requires the GitHub CLI (`gh`). The separate MCP probe (`just check-mcp`) also needs the `repomix` MCP server from npm, at the version pinned in `dstack-core`'s `mcp.json`.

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
