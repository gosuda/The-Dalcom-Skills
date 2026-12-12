# Install proof

Each supported surface, exercised against this tree rather than read from a document. These runs
were recorded against 28 job-named plugins and 543 skills on branch `feat/prompt-stack-2.1` at
`releaseVersion` 2.1.0; for the current topology see `catalog/plugins.json` and the generated
`docs/specs/skill-index.md`.

The Agent Skills validation below was re-run 2026-09-05 against the tree as it then stood.
Every other section keeps the run it recorded, with its own date where one was captured. A
section that gives a command shape rather than a run, or names a lane nobody could exercise
here, says which.

`docs/specs/distribution-surfaces.md` carries the specifications and their citations. This file
carries what was executed and what it returned, plus any command shape it labels as such.

## Agent Skills validation

The GitHub CLI validates every skill against the Agent Skills specification. (The retired Agent Plugins specification adopted the same skill format; the skill tree is unchanged by the surface retirement.)

Run 2026-09-05. The counts are that run's own, and on 2026-09-05 they matched the tree as it
then stood: `check-plugin-surfaces` printed the same 543.

```shell
$ gh skill publish --dry-run
warning	[plugins] odin-agent/agent-environment-retrospective	recommended field missing: license
warning	[plugins] odin-agent/agents-md	recommended field missing: license
... 541 more lines of the same shape, one per skill ...
warning		secret scanning is not enabled. Recommended to prevent accidental credential exposure (gh repo edit --enable-secret-scanning)
warning		secret scanning push protection is not enabled. Blocks pushes containing secrets (gh repo edit --enable-secret-scanning-push-protection)
warning		no active tag protection rulesets found. Consider protecting tags to ensure immutable releases (Settings > Rules > Rulesets)

Dry run complete. Use without --dry-run to publish.
$ echo $?
0
```

All 543 skill directories were discovered under the `[plugins]` label, which is the
`plugins/{scope}/skills/*/SKILL.md` convention that `gh skill publish --help` enumerates. The only
per-skill finding was `recommended field missing: license`, 543 times.

That warning is accepted, not fixed. `license` is optional in the Agent Skills specification, this
tree has mixed provenance, and third-party attribution lives in `licenses/NOTICE`. A uniform
per-skill value would misstate the provenance of an adapted skill.

The three repository-level advisories (secret scanning, push protection, tag protection) name
GitHub settings, not tree content; they belong to the repository owner.

## Per-skill install

`gh skill install` accepts an exact repository path, which skips a full tree traversal. At a tree
of this scale that matters; the current count is in the generated `docs/specs/skill-index.md`.

Command shape rather than a run record: no output or exit code is captured below.

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-core/skills/dstack-guide \
  --agent claude-code --scope user
```

## Codex marketplace

Run against an isolated `CODEX_HOME` so no user configuration changed. codex-cli 0.151.0, run
2026-09-04 against this tree at `releaseVersion` 2.1.0. Output below is verbatim; the PATH-alias
warning is Codex refusing to write helper binaries under the temporary `CODEX_HOME`, not a tree
finding.

```shell
$ codex plugin marketplace add /home/alpha/.claude/claude/.outline/worktree/prompt-stack
Added marketplace `dstack` from /home/alpha/.claude/claude/.outline/worktree/prompt-stack.
Installed marketplace root: /home/alpha/.claude/claude/.outline/worktree/prompt-stack

$ codex plugin add dstack-core@dstack --json
{
  "pluginId": "dstack-core@dstack",
  "name": "dstack-core",
  "marketplaceName": "dstack",
  "version": "2.1.0",
  "installedPath": ".../plugins/cache/dstack/dstack-core/2.1.0",
  "authPolicy": "ON_USE"
}
```

All 8 `dstack-core` skills materialized under the install cache, which proves Codex resolved the
fixed `skills/` location through `.codex-plugin/plugin.json` in Legacy format without the manifest
declaring it. `codex plugin list --json` then reported the plugin installed and enabled, with
`installPolicy: AVAILABLE` and `source.path` pointing at `plugins/dstack-core` under the marketplace
root.

One quirk worth recording: `codex plugin list` reports `available: []` for a local marketplace
both before and after an install. Installing by name from that same marketplace works, so this is a
listing behavior rather than a manifest defect.

## Claude Code marketplace

Run against an isolated `CLAUDE_CONFIG_DIR`. No user configuration changed. Claude Code 2.1.259,
run 2026-09-04 against this tree at `releaseVersion` 2.1.0. Output below is verbatim.

```shell
$ claude plugin marketplace add /home/alpha/.claude/claude/.outline/worktree/prompt-stack
✔ Successfully added marketplace: dstack (declared in user settings)

$ claude plugin install dstack-core@dstack
✔ Successfully installed plugin: dstack-core@dstack (scope: user)

$ claude plugin list
Installed plugins:

  ❯ dstack-core@dstack
    Version: 2.1.0
    Scope: user
    Status: ✔ enabled
```

## Cursor marketplace

Partly proven. The CLI takes a git repository URL and rejects a local path, so the directory that
proved Codex and Claude Code cannot be used here:

```shell
$ cursor-agent plugin marketplace add /tmp/odin-ship-v2
Invalid URL format. Expected: github.com/owner/repo or https://github.example.com/owner/repo
```

Against the remote, Cursor accepts the repository. `cursor-agent plugin marketplace list` shows the
entry:

```
dstack    user    https://github.com/gosuda/dalcom-skills
```

The fetch does not complete on this host. The failure is a filesystem permission, and nothing in the tree causes it:

```shell
$ cursor-agent plugin marketplace add github.com/gosuda/dalcom-skills
Fetching plugins from github.com/gosuda/dalcom-skills...
EACCES: permission denied, mkdir '/home/alpha/.cursor/plugins'
```

One half of this is now settled and the other is not. Cursor indexes a repository rather than a ref,
so the `.cursor-plugin/marketplace.json` it reads is the one on the default branch; that registry
reached the default branch at `31d7c15c`, so the merge this paragraph once waited on has happened.
The registry is generated to the documented schema with repository-relative sources and is asserted
by `check-plugin-surfaces`. What remains untested is Cursor's own parse of it, because this machine's
plugin cache still holds the entry it indexed from the feature branch, at
`7f996aac4a86a8d8378d73c1bd6afa541d134447`. That SHA is reachable from the default branch, since the
merge was a fast-forward, so the pin is stale rather than broken. Re-indexing is one command,
`cursor-agent plugin marketplace update dstack`, and it belongs to whoever owns the
machine: it mutates a consumer cache outside this repository, so no gate here runs it.

## Devin native plugins

Run 2026-12-13 with Devin CLI 3000.17.16 against this tree at `releaseVersion` 2.2.12. The run used
an isolated `HOME`, a local credential fixture, and `--local`, so neither a real user configuration nor
the personal cloud plugin manifest changed. The fixture was not a real organization login, so organization
policy verification was outside this proof; plugin discovery, manifest parsing, skill loading, and MCP
declaration loading were the surfaces under test.

- `devin plugins install --local ./plugins/dstack-core --yes` succeeded. Its preview listed all 85
  `/dstack-core:<slug>` skills and `mcp: repomix` with `npx -y repomix@1.19.0 --mcp --compress`.
- The same command succeeded for every `./plugins/dstack-*` directory. `devin plugins list` then printed
  `Plugins  20 installed`, with every plugin at `v2.2.12` and its local source path.
- `devin plugins info dstack-core` printed 85 `/dstack-core:` skill lines and the `repomix` MCP server
  command. This proves the documented `mcpServers: "mcp.json"` declaration resolves the shared dotless
  file in the Devin-native layout.

Root meta-plugin run 2026-12-13 with the same CLI, credential fixture, and isolation at `releaseVersion`
2.2.13:

- Before the fix, `devin plugins install --local . --yes` exited 1 and reported that the checkout was a
  plugin marketplace, not a plugin.
- After generating root `.devin-plugin/plugin.json`, the same command exited 0 and installed `dstack`
  at `v2.2.13`.
- `devin plugins list` printed `Plugins  21 installed`: the root `dstack` meta-plugin plus all 20 module
  plugins, each at `v2.2.13`.
- Reading `devin plugins info <plugin>` for every module produced 330 `<plugin>:<slug>` skill lines in
  total, with no module reporting zero skills.

## Manifest name parity

Codex resolves a plugin's namespace from the dotdir manifest list only, never from a root file. If the eight dotdir manifests under one plugin carry different names, Codex namespaces the plugin under one name and loads its components under another. With no root manifests, every plugin resolves through `.codex-plugin/plugin.json`, first in `DISCOVERABLE_PLUGIN_MANIFEST_PATHS`, in Legacy format.

`check-plugin-surfaces` asserts the parity. The assertion is mutation-verified: changing one
plugin's `.claude-plugin/plugin.json` name produced exactly one `name differs` error, and
regenerating restored a clean run.

## Grok and Kimi lanes

Unproven on this machine, matching how this file already treats the unexercised Cursor parse. The Grok registry is generated to the documented `{"type": "local", "path"}` shape and the Kimi registry to a local-clone `../plugins/<id>` shape; both are asserted by `check-plugin-surfaces`. Grok's `owner/repo#subdir` install and Kimi's absolute-path local-clone install need a live probe against Grok Build v1.0.13 or later and Kimi Code CLI 0.40.1 or later.

## omp marketplace

Run on 2026-12-04 with `omp --version` `omp/19.4.2`. Every command ran from `/tmp` with stdin closed.

Isolated run against the local checkout, with `HOME` set to a throwaway directory:

- `omp plugin marketplace add /home/alpha/.claude/claude` and `omp plugin install dstack-core@dstack` both succeeded. `omp plugin list --json` showed `dstack-core@dstack` at version 2.1.24.
- `omp read skill://dstack-guide:1-3` printed the `dstack-guide` frontmatter from the cached plugin tree.
- The cached `.omp-plugin/plugin.json` of `dstack-core` gave `"mcpServers": "./mcp.json"`.
- `fd -H mcp.json` under the cached `dstack-core` tree found `mcp.json`, which holds the `repomix` server. The installer copies the file that the manifest names.
- `~/.omp/marketplaces.json` did not exist afterwards, so the real omp home stayed untouched.
- Registry precedence: a scratch tree with a full `.claude-plugin/marketplace.json` and an `.omp-plugin/marketplace.json` that listed one plugin named `omp-only-marker` made `omp plugin discover dstack` list only `omp-only-marker`. omp reads the omp registry first.

Real run against GitHub `gosuda/dalcom-skills`, the source that Claude Code uses:

- `omp plugin marketplace add gosuda/dalcom-skills` succeeded. `main` held no `.omp-plugin/` at that time, so omp used the `.claude-plugin/marketplace.json` fallback and installed version 2.1.23.
- `omp plugin install <id>` ran at user scope for the 16 ids that `enabledPlugins` in `~/.claude/settings.json` marks as true for `@dstack`. All 16 succeeded.
- `omp plugin list --json` listed 16 marketplace entries. One skill from each of the 16 plugins resolved through `omp read skill://<skill>:1-3`.
- `omp read skill://dstack-guide:1-3` resolved. Before the install it printed `Unknown skill: dstack-guide` and exited 1.
- `omp read skill://minimap:1-3` printed `Unknown skill: minimap` and exited 1. `minimap` belongs to `dstack-planning`, which Claude Code does not enable, so omp holds the same 16 plugins and not all 22.
- omp wrote `~/.omp/marketplaces.json` and `~/.omp/plugins/installed_plugins.json`.
- The cached 2.1.23 `dstack-core` tree holds `mcp.json` with the `repomix` server, and its `.claude-plugin/plugin.json` declares `"mcpServers": "./mcp.json"`. omp reads `.omp-plugin/plugin.json` first and `.claude-plugin/plugin.json` next, so the fallback manifest already names the file. This run did not start the server.
