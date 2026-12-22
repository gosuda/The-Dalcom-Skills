# Install proof

Recorded runs against this tree, each under its own run date and qualifications. Every section keeps the run it recorded, with its date and tool version where captured. A section that gives a command shape rather than a run, or names a lane nobody could exercise here, says which.

`docs/specs/distribution-surfaces.md` carries the specifications and their citations. This file carries what was executed and what it returned, plus any command shape it labels as such. The dated Hermes record (run 2026-10-30) remains in `docs/specs/distribution-surfaces.md` and is not repeated here.

## Agent Skills validation

The GitHub CLI validates every skill against the Agent Skills specification.

Run 2026-12-18 with `gh version 2.108.0 (2026-12-16)` against this tree at `releaseVersion` 3.0.0. The counts match the tree as it stood: `check-plugin-surfaces` and `check-skill-routes` printed the same 320 skills across 20 plugins. The abridged transcript preserves the per-skill warning shape; it is not a complete warning inventory.

```shell
$ gh skill publish --dry-run
warning	[plugins] dstack-code/ast-grep	recommended field missing: license
warning	[plugins] dstack-code/cli-for-agents	recommended field missing: license
... 318 more lines of the same shape, one per skill ...

Dry run complete. Use without --dry-run to publish.
$ echo $?
0
```

All 320 skill directories were discovered under the `[plugins]` label, which is the `plugins/{scope}/skills/*/SKILL.md` convention that `gh skill publish --help` enumerates. In that abridged transcript, the only per-skill finding recorded was `recommended field missing: license`, 320 times.

That warning is accepted, not fixed. `license` is optional in the Agent Skills specification, this tree has mixed provenance, and third-party attribution lives in `licenses/NOTICE`. A uniform per-skill value would misstate the provenance of an adapted skill.

### Repository-level warning rerun

Run 2026-12-19 with `gh version 2.108.0 (2026-12-16)` against commit `79298a31495a03169f29f7f7eeb0f04392ae250b` in a clean extracted copy of that commit, using an isolated empty `HOME` and the canonical GitHub remote `https://github.com/gosuda/The-Dalcom-Skills.git`. The repository rulesets API on the same date returned active branch rulesets only and no tag ruleset.

```shell
$ gh skill publish --dry-run
warning	[plugins] dstack-code/ast-grep	recommended field missing: license
warning	[plugins] dstack-code/cli-for-agents	recommended field missing: license
... 318 more lines of the same shape, one per skill ...
warning		no active tag protection rulesets found. Consider protecting tags to ensure immutable releases (Settings > Rules > Rulesets)

Dry run complete. Use without --dry-run to publish.
$ echo $?
0
```

The transcript is abridged and preserves warning order. The run produced 321 warnings: 320 per-skill license warnings plus one repository-level tag-protection warning, while the only per-skill finding remained `recommended field missing: license`, 320 times.

## Per-skill install

`gh skill install` accepts an exact repository path, which skips a full tree traversal. At a tree of this scale that matters; the current count is in the generated `docs/specs/skill-index.md`.

Command shape rather than a run record: no output or exit code is captured below.

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-core/skills/dstack-guide \
  --agent claude-code --scope user
```

## Codex marketplace

Run against an isolated `CODEX_HOME` so no user configuration changed. `codex-cli 0.179.0`, run 2026-12-18 against this tree at `releaseVersion` 3.0.0. Output below is verbatim; the PATH-alias warning is Codex refusing to write helper binaries under a temporary directory, not a tree finding.

```shell
$ codex plugin marketplace add /home/alpha/.claude/claude/.outline/worktree/dstack-3-0
Added marketplace `dstack` from /home/alpha/.claude/claude/.outline/worktree/dstack-3-0.
Installed marketplace root: /home/alpha/.claude/claude/.outline/worktree/dstack-3-0

$ codex plugin add dstack-core@dstack --json
{
  "pluginId": "dstack-core@dstack",
  "name": "dstack-core",
  "marketplaceName": "dstack",
  "version": "3.0.0",
  "installedPath": ".../plugins/cache/dstack/dstack-core/3.0.0",
  "authPolicy": "ON_USE"
}
```

All 86 `dstack-core` skills resolved through `.codex-plugin/plugin.json` in Legacy format without the manifest declaring `skills/`. One quirk worth recording: `codex plugin list` reports `available: []` for a local marketplace both before and after an install. Installing by name from that same marketplace works, so this is a listing behavior rather than a manifest defect.

## Claude Code marketplace

Run against an isolated `CLAUDE_CONFIG_DIR`. No user configuration changed. Claude Code `2.1.352`, run 2026-12-18 against this tree at `releaseVersion` 3.0.0. Output below is verbatim for the installed DStack plugins.

```shell
$ claude plugin marketplace add /home/alpha/.claude/claude/.outline/worktree/dstack-3-0
✔ Successfully added marketplace: dstack (declared in user settings)

$ claude plugin install dstack-core@dstack
✔ Successfully installed plugin: dstack-core@dstack (scope: user)

$ claude plugin install dstack-code@dstack
✔ Successfully installed plugin: dstack-code@dstack (scope: user)

$ claude plugin list
Installed plugins:

  ❯ dstack-code@dstack
    Version: 3.0.0
    Scope: user
    Status: ✔ enabled

  ❯ dstack-core@dstack
    Version: 3.0.0
    Scope: user
    Status: ✔ enabled
```

## Cursor marketplace

Partly proven. The CLI takes a git repository URL and rejects a local path, so the directory that proved Codex and Claude Code cannot be used here.

The `.cursor-plugin/marketplace.json` registry is generated to the documented schema at the catalog `releaseVersion` with repository-relative sources. `check-plugin-surfaces` asserts its entry count and source prefixes, and `render-plugin-surfaces.mjs --check` asserts that it matches the catalog. Live Cursor CLI re-indexing (`cursor-agent plugin marketplace update dstack`) mutates a consumer cache outside this repository, so no gate here runs it.

## Devin native plugins

`check-plugin-surfaces` asserts the root `.devin-plugin/plugin.json` meta-plugin and all 20 module `.devin-plugin/plugin.json` manifests at the catalog `releaseVersion`, including the `mcpServers: "mcp.json"` declaration on `dstack-core`. Live re-verification at 3.0.0 on this host with `devin 3000.16.16` exited non-zero because `devin plugins install` requires an active `devin auth login` session; an earlier isolated local-credential fixture run on 2026-12-13 confirmed `.devin-plugin/plugin.json` parsing, root meta-plugin loading, and `mcp.json` resolution before the 3.0.0 release bump.

## Manifest name parity

Codex resolves a plugin's namespace from the dotdir manifest list only, never from a root file. If the dotdir manifests under one plugin carry different names, Codex namespaces the plugin under one name and loads its components under another. With no root manifests, every plugin resolves through `.codex-plugin/plugin.json`, first in `DISCOVERABLE_PLUGIN_MANIFEST_PATHS`, in Legacy format.

`check-plugin-surfaces` asserts the parity by comparing every dotdir manifest name with the catalog id. A mismatch prints `<id>: <dotdir>/plugin.json name is <name>, catalog id is <id>`. In a mutation run, changing one plugin's `.claude-plugin/plugin.json` name produced one error, and regenerating restored a clean run.

## Grok and Kimi lanes

Unproven on this machine, matching how this file treats the unexercised Cursor parse. The Grok registry is generated to the documented `{"type": "local", "path"}` shape and the Kimi registry to a local-clone `../plugins/<id>` shape, both at the catalog `releaseVersion`. `check-plugin-surfaces` asserts their entry counts and source prefixes, and `render-plugin-surfaces.mjs --check` asserts that they match the catalog. Grok's `owner/repo#subdir` install and Kimi's absolute-path local-clone install need a live probe against Grok Build v1.0.13 or later and Kimi Code CLI 0.40.1 or later.

## omp marketplace

Run on 2026-12-18 with `omp/19.8.2` against this tree at `releaseVersion` 3.0.0. Every command ran with an isolated `HOME` and stdin closed so no user configuration changed.

```shell
$ omp plugin marketplace add /home/alpha/.claude/claude/.outline/worktree/dstack-3-0
✓ Added marketplace: /home/alpha/.claude/claude/.outline/worktree/dstack-3-0

$ omp plugin install dstack-core@dstack
✓ Installed dstack-core from dstack (3.0.0)

$ omp plugin list --json
{
  "npm": [],
  "marketplace": [
    {
      "id": "dstack-core@dstack",
      "scope": "user",
      "entries": [
        {
          "scope": "user",
          "installPath": ".../.omp/plugins/cache/plugins/dstack___dstack-core___3.0.0",
          "version": "3.0.0"
        }
      ]
    }
  ]
}
```

The cached `.omp-plugin/plugin.json` of `dstack-core` declares `"mcpServers": "./mcp.json"` alongside the copied `mcp.json` holding the `repomix` server, and `~/.omp/marketplaces.json` stayed untouched outside the isolated `HOME`.
