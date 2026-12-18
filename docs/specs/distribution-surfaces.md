# Distribution surfaces

Verified 2026-09-01 against vendor specifications, vendor source code, vendor documentation, and the tools installed on this machine; the Codex manifest, Grok, and Kimi rows were verified 2026-09-03. Re-verify any row older than one release cycle. The omp rows were verified 2026-12-04. The Devin rows were verified 2026-12-13 against official Devin documentation.

## Purpose

This repository dropped npm distribution. It now ships one skill tree through exactly nine harness surfaces, plus per-skill install:

1. The Claude Code plugin marketplace
2. The OpenAI Codex plugin marketplace
3. The Cursor plugin marketplace
4. The Grok plugin marketplace
5. The Kimi Code plugin marketplace
6. Hermes Agent native plugins, installed per plugin directory
7. Antigravity (AGY) plugins, installed via `.antigravity-plugin/` manifests
8. The omp plugin marketplace, installed via `.omp-plugin/` manifests
9. Devin native plugins, installed through the repository-root meta-plugin or per plugin directory through `.devin-plugin/` manifests

The Agent Plugins standard surface was retired on 2026-09-03; no root `plugins/<id>/plugin.json` ships anymore. This document records what each surface requires, the repository layout that satisfies all nine at once, and the toolchain versions the gates run on (dated readings and live CI pins are distinguished in the toolchain section).

## How to read the evidence

Each claim ends with a tag: `(Tier N, source, confidence)`.

Tiers:

- Tier 1: specification text, vendor source code, or a command executed locally, read or run verbatim.
- Tier 2: official vendor documentation, or the vendor release API on GitHub.
- Tier 3: release aggregator data (endoflife.date).
- Tier 4: official vendor changelog or forum announcement.

Confidence: Verified covers Tier 1 and Tier 2. Probable covers Tier 3 and Tier 4. Speculative means unconfirmed.

Corrections applied to earlier findings:

- The Claude Code manifest-authority field is `strict`, not `requireManifest`. Neither the vendor docs nor the schemastore schema contains `requireManifest`.
- The Cursor skills reference moved. `cursor.com/docs/reference/skills` no longer serves; the live page is `cursor.com/docs/skills`.
- "Repository doctrine pins the Node LTS" could not be confirmed. No `engines` field or package-manager manifest pins Node, while CI separately pins `node-version: "26.15.0"` in `.github/workflows/ci.yml`; the toolchain section separates that live CI pin from dated local readings.

## SKILL.md format

Skill files follow the Agent Skills specification (Tier 1, source: https://agentskills.io/specification, verified):

- `name`: required, 1 to 64 characters, lowercase alphanumerics and hyphens, no leading, trailing, or consecutive hyphens, and it must match the parent directory name.
- `description`: required, 1 to 1024 characters.
- `license`: optional.
- `compatibility`: optional, 1 to 500 characters.
- `metadata`: optional, a map from string keys to string values.
- `allowed-tools`: optional, a space-separated string, marked experimental.

## Codex marketplace

Codex reads repo marketplaces from the first of, in order: `.agents/plugins/marketplace.json`, `.agents/plugins/api_marketplace.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`. The constant is `MARKETPLACE_MANIFEST_RELATIVE_PATHS` (Tier 1, source: openai/codex `codex-rs/core-plugins/src/marketplace.rs` lines 20-25, verified). The vendor docs describe `$REPO_ROOT/.agents/plugins/marketplace.json` as the repo-scoped list and call the `.claude-plugin/` layout "legacy-compatible" (Tier 2, source: https://developers.openai.com/plugins/build/plugins.md, verified).

This tree ships no `.agents/` directory, so Codex resolves `.claude-plugin/marketplace.json`. `.codex-plugin/marketplace.json` is not in the candidate list; it is generated as forward-compat and is inert today (Tier 1, source: repository files and `scripts/plugin-surfaces.mjs`, verified 2026-09-03). The active `.claude-plugin/marketplace.json` entries use plain string sources `"./plugins/<module>"` (`renderClaudeMarketplace`); the object form `{"source": "local", "path": "./plugins/<module>"}` appears only in the separate forward-compatible `.codex-plugin/marketplace.json` (`renderCodexMarketplace`), not in the file Codex currently reads.

### Marketplace entry

Entry fields, from the serde struct `RawMarketplaceManifestPlugin`: `name` (required), `source` (required), `policy` (default), `category` (default), plus flattened extra fields (Tier 1, source: marketplace.rs lines 984-994, verified).

- `source` may be a plain relative path string or an object. The docs show `"source": "local"` with `path`, and also plain-string local paths (Tier 2, source: https://developers.openai.com/plugins/build/plugins.md, verified).
- A local `path` must start with `./`, resolve against the marketplace root, and stay inside that root. The parser strips the `./` prefix, rejects paths whose components are not all `Normal`, and reports "local plugin source path must stay within the marketplace root" (Tier 1, source: marketplace.rs lines 661-685, verified).
- `policy.installation` values shown by the docs: `AVAILABLE`, `INSTALLED_BY_DEFAULT`, `NOT_AVAILABLE`. `policy.authentication` decides install-time or first-use auth (Tier 2, source: https://developers.openai.com/plugins/build/plugins.md, verified).

### Category: gap closed

`category` is a free string, not a validated enum. The deserializer types it `Option<String>`; `plugin_interface_with_marketplace_category` copies it verbatim into the interface with the comment "Marketplace taxonomy wins when both sources provide a category". No fixed set appears anywhere in the parsing path (Tier 1, source: marketplace.rs lines 939-948 and 986-992, verified). The docs say "Always include ... `category`" but enumerate no permitted values; their examples use `Productivity` (Tier 2, source: https://developers.openai.com/plugins/build/plugins.md, verified). The manifest parser defaults the derived interface category to `"Other"` when the marketplace gives none (Tier 1, source: `codex-rs/core-plugins/src/agent_plugin_manifest.rs`, verified).

### Manifest precedence

Per-plugin resolution order, from `find_plugin_manifest_path`:

1. Root `plugin.json`, when its `$schema` is an Agent Plugins URI. This tree ships no root manifests, so this step never fires here.
2. Otherwise the first existing file among `DISCOVERABLE_PLUGIN_MANIFEST_PATHS`: `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`.

(Tier 1, source: `codex-rs/utils/plugins/src/plugin_namespace.rs` and `codex-rs/exec-server-protocol/src/protocol.rs` lines 46-50, verified.)

With no root manifests, every plugin resolves through `.codex-plugin/plugin.json`, first in the list. That flips Codex from the AgentPlugin format to the Legacy format: the MCP default filename becomes `.mcp.json` with a dot, so a plugin shipping the dotless `mcp.json` must declare `mcpServers` explicitly or its MCP silently stops loading (Tier 1, source: `codex-rs/core-plugins/src/manifest.rs` and `DEFAULT_SKILLS_DIR_NAME` in `codex-rs/core-plugins/src/loader.rs` line 68, verified 2026-09-03).

### Legacy manifests in Codex

The Legacy deserializer is `RawPluginManifest` (`codex-rs/core-plugins/src/manifest.rs` lines 45-74): `rename_all = "camelCase"`, every field `#[serde(default)]`, no `deny_unknown_fields`, so unknown keys are ignored and every field is optional to the parser (Tier 1, source: manifest.rs, verified 2026-09-03).

- Skills default to `skills/` (`DEFAULT_SKILLS_DIR_NAME`, `codex-rs/core-plugins/src/loader.rs` line 68), so the generated manifests leave `skills` unset (Tier 1, verified 2026-09-03).
- `resolve_manifest_path` (manifest.rs lines 597-655) strips a leading `./` and warns-and-drops any `mcpServers` value without it, which is why the generated value is exactly `./mcp.json` (Tier 1, verified 2026-09-03).

Divergence worth recording: the published schemastore schema at `https://www.schemastore.org/codex-plugin-manifest.json` sets `additionalProperties: false` and does not list `$schema`, so a manifest carrying `$schema` invalidates its own file under that schema; it also requires `author`, `interface.longDescription`, `interface.developerName`, `interface.capabilities`, and `interface.defaultPrompt`, none of which the Rust deserializer requires. The generated manifests satisfy the deserializer, not that schema (Tier 1, source: the fetched schema and manifest.rs, verified 2026-09-03).

### Install commands

- `codex plugin add PLUGIN@MARKETPLACE` (Tier 1, source: `codex-rs/cli/src/plugin_cmd.rs`, `bin_name = "codex plugin add"`, value `PLUGIN[@MARKETPLACE]`, verified).
- `codex plugin marketplace add owner/repo` (Tier 1, source: `codex-rs/cli/src/marketplace_cmd.rs`, verified; Tier 2, source: https://developers.openai.com/plugins/build/plugins.md, verified).

## Claude Code marketplace

The registry is `.claude-plugin/marketplace.json` at the repository root. Required top-level fields: `name`, `owner` (`name` required; `email`, `url` optional), `plugins`. Each entry requires `name` and `source` (Tier 2, source: https://code.claude.com/docs/en/plugin-marketplaces, verified; Tier 2, source: https://json.schemastore.org/claude-code-marketplace.json, `required` arrays match, verified).

The schemastore schema `$schema` URL is `https://json.schemastore.org/claude-code-marketplace.json` (Tier 2, source: https://json.schemastore.org/claude-code-marketplace.json, verified).

### Plugin entries and sources

An in-repository plugin uses a relative path string starting with `./`. Paths resolve against the marketplace root, "which is the directory containing `.claude-plugin/`", not against `.claude-plugin/` itself (Tier 2, source: https://code.claude.com/docs/en/plugin-marketplaces, "Relative paths" section, verified).

### Per-plugin manifest

The per-plugin manifest is `.claude-plugin/plugin.json`. It is optional: without one, Claude Code discovers components in default locations and derives the plugin name from the directory name (Tier 2, source: https://code.claude.com/docs/en/plugins-reference, verified).

Correction: the field that controls manifest authority is `strict`, a marketplace-entry field, default true. The docs define it as "Controls whether `plugin.json` is the authority for component definitions (skills, agents, hooks, MCP servers, output styles)" (Tier 2, source: https://code.claude.com/docs/en/plugin-marketplaces, "Strict mode" section, verified). `requireManifest` appears in neither the docs nor the schemastore schema (Tier 2, sources: both, verified as absent).

Only `plugin.json` belongs inside `.claude-plugin/`: "All other directories (commands/, agents/, skills/, workflows/, output-styles/, themes/, monitors/, hooks/) must be at the plugin root" (Tier 2, source: https://code.claude.com/docs/en/plugins-reference, "File locations reference", verified).

Claude Code does not read the Agent Plugins root `plugin.json`. The docs describe only `.claude-plugin/plugin.json` as the manifest location, and the installed binary contains 15 occurrences of the string `.claude-plugin/plugin.json` and zero occurrences of `agent-plugins` (Tier 2, sources: https://code.claude.com/docs/en/plugins-reference and the installed `~/.local/share/claude/versions/2.1.251` binary, verified). String counts are evidence of absence, not proof; treat vendor adoption announcements as the trigger to re-check.

### Components

Manifest component path fields: `skills`, `commands`, `agents`, `workflows`, `hooks`, `mcpServers`, `outputStyles`, `lspServers`, `experimental.themes`, `experimental.monitors` (Tier 2, source: https://code.claude.com/docs/en/plugins-reference, "Component path fields" table, verified).

`skills` adds to the default scan: "The default `skills/` directory is always scanned, and directories listed in `skills` are loaded alongside it" (Tier 2, source: plugins-reference, "Path behavior rules", verified). `commands`, `agents`, `workflows`, `outputStyles`, and the experimental fields replace their defaults instead (Tier 2, source: plugins-reference, verified).

### MCP configuration

Claude Code reads plugin MCP configuration from `.mcp.json` at the plugin root by default, or inline in plugin.json (Tier 2, source: plugins-reference, "MCP servers" section, verified).

The manifest `mcpServers` field accepts a path: type `string|array|object`, described as "MCP config paths or inline config", example `"./my-extra-mcp-config.json"` (Tier 2, source: plugins-reference, "Component path fields" table, verified).

Shared-file claim, stated precisely: one shared `mcp.json` serves every MCP-capable plugin surface. Claude Code, Codex, Grok, Antigravity, omp, and Devin load it, where a plugin ships it, only through an explicit conditional `mcpServers` entry (added only when the plugin ships `mcp.json`): the first five otherwise default to the dotted `.mcp.json` or their own manifest format, and Devin's dotless-file convention applies only to Agent Plugins root manifests. Cursor discovers the dotless file by default. Kimi takes the servers inline instead: its `mcpServers` is a server map, not a path, so the generator reads `mcp.json` and inlines its `mcpServers` value verbatim. Mechanism verified at Tier 2 for Claude Code and Devin and Tier 1 for Codex and Grok.

Repository state as read 2026-12-13: the Claude Code, Codex, Grok, Antigravity, and omp manifests for `dstack-core` declare `"mcpServers": "./mcp.json"`, while the Devin manifest declares `"mcpServers": "mcp.json"`, and `plugins/dstack-core/.kimi-plugin/plugin.json` carries the inlined server map. Cursor relies on its dotless-file default. No other plugin ships `mcp.json`, so the other 19 plugin directories omit the key. The Claude Code, Codex, Grok, Antigravity, and omp renderers add `"./mcp.json"` only when a plugin ships `mcp.json`; the Devin renderer adds `"mcp.json"` under the same condition; Kimi inlines under that condition; the Cursor manifest renderer adds no `mcpServers` key, conditionally or otherwise, and Cursor relies on its dotless-file default (Tier 1, source: repository files and `scripts/plugin-surfaces.mjs`, verified 2026-12-13).

### Skill discovery

Plugin skills follow the `skills/<name>/SKILL.md` structure, one level deep. A single `SKILL.md` at the plugin root loads as a one-skill plugin when there is no `skills/` directory and no `skills` field (Tier 2, source: plugins-reference, verified). The docs document no recursive walk; Cursor, by contrast, documents one explicitly (see below).

### Install commands

`/plugin marketplace add owner/repo`, then `/plugin install name@marketplace` (Tier 2, source: https://code.claude.com/docs/en/plugin-marketplaces and https://code.claude.com/docs/en/discover-plugins, verified).

## Cursor marketplace

Plugin marketplace support arrived in Cursor 2.5, released 2026-02-17 (Tier 4, source: https://cursor.com/changelog/page/11 and https://forum.cursor.com/t/cursor-2-5-plugins/152124, probable).

### Registry file

The registry is one combined `.cursor-plugin/marketplace.json` at the repository root. Required: `name` (kebab-case), `owner` (`name` required, `email` optional), `plugins`. The plugins array takes at most 500 entries (Tier 2, source: https://cursor.com/docs/reference/plugins, "Marketplace manifest fields" table, verified). The generated registry also carries `metadata` with `description` and the catalog `releaseVersion` (`renderCursorMarketplace` in `scripts/plugin-surfaces.mjs`).

### Formats

Cursor loads both formats, identified by manifest location (Tier 2, source: https://cursor.com/docs/reference/plugins, "Supported plugin formats" table, verified):

- Agent Plugins: root `plugin.json`, components skills and MCP servers. This tree ships no root manifests, so this format never fires here.
- Cursor Plugins: `.cursor-plugin/plugin.json`, components skills, MCP servers, rules, agents, commands, hooks, variables.

This tree ships the Cursor Plugins format only: `.cursor-plugin/plugin.json` declares identity alone and lets Cursor's defaults resolve `skills/` and the dotless `mcp.json` (Tier 1, source: repository files and `scripts/plugin-surfaces.mjs`, verified 2026-09-03). `renderCursorPluginManifest` emits no `mcpServers` key; a conditional declaration for plugins shipping `mcp.json` is only the fallback in open question 4, not current generated output.

Entry `source` is a relative path string or an object with `path` and options (Tier 2, source: "Plugin entry fields" table, verified). The submission checklist requires "All paths in manifest are relative and valid (no `..`, no absolute paths)" (Tier 2, source: same page, verified). Whether a bare `.` (the marketplace root itself) is rejected is not settled by the docs; see open questions.

### Skill discovery

Cursor walks a skills root recursively: "Cursor walks the skills root recursively and picks up any `SKILL.md` it finds" (Tier 2, source: https://cursor.com/docs/skills, "Nested skill directories", verified). This differs from the Claude Code documented shape, which names one level.

## Grok marketplace

Grok Build v1.0.13, released 2026-08-28 (Tier 1, source: the `xai-org/grok-build` repository main branch, verified 2026-09-03).

### Registry file

The registry is `.grok-plugin/marketplace.json` at the repository root. Grok probes the marketplace file first, then `.grok-plugin/plugin.json` as the second marketplace-index candidate, so that filename must never appear at the repository root (Tier 1, source: `crates/codegen/xai-grok-agent/src/plugins/index.rs`, verified 2026-09-03). This tree carries it only under `plugins/<id>/`, so there is no collision.

The local source discriminator is `type`, not `source`: the documented example is `{"type": "local", "path": "./plugins/gdrive"}` (Tier 2, source: `09-plugins.md` lines 191-205, verified 2026-09-03). The parser normalizes a `source`-tagged object too (`index.rs` lines 121-138), but the generated entries use the documented `type` spelling (Tier 1, verified 2026-09-03). A local `path` resolves against the marketplace root and rejects `..` and absolute paths (Tier 1, source: `types.rs` lines 40-89, verified 2026-09-03).

### Per-plugin manifest

`PluginManifest` (`crates/codegen/xai-grok-agent/src/plugins/manifest.rs` lines 119-155, `rename_all = "camelCase"`) requires `name` only; unknown fields are silently ignored (Tier 1, verified 2026-09-03).

- Skills default to the convention directory `skills/`, so the generated manifests leave `skills` unset.
- The MCP default filename is the dotted `.mcp.json` (Tier 1, source: `manifest.rs` lines 187-193, verified 2026-09-03), so a plugin shipping the dotless `mcp.json` must declare `mcpServers` explicitly; the gate asserts this.
- The name grammar rejects periods (Tier 1, source: `manifest.rs` lines 19-36, verified 2026-09-03): one of the two harnesses that forced the catalog id intersection.
- `owner` is `IndexOwner` `{name, email?}` with no `url` field, so the registry carries name only.
- Catalog tags map to `keywords`, not `tags`: Grok's `tags` are request matchers, while this catalog's tags are descriptive.

### Install commands

- `grok plugin marketplace add owner/repo` (Tier 2, source: vendor plugin docs, verified 2026-09-03).
- `grok plugin install owner/repo#subdir` selects one plugin subdirectory and combines with `@ref` (Tier 2, source: `09-plugins.md` line 74, verified 2026-09-03).

## Kimi marketplace

Kimi Code CLI `@moonshot-ai/kimi-code` 0.40.1, released 2026-09-02 (Tier 1, source: the npm package and its repository, verified 2026-09-03).

### Registry file

The registry is `.kimi-plugin/marketplace.json`, carrying `version: "2"` as in the vendor's documented example (Tier 2, source: vendor plugin docs, verified 2026-09-03). `resolveEntrySource` (`marketplace.ts` lines 236-249) resolves a relative source against the registry's own directory, which is `.kimi-plugin/`, so the generated sources read `../plugins/<id>` (Tier 1, verified 2026-09-03).

Served over https, the same relative source resolves to a raw URL that `parseGithubRepo` rejects because it requires exactly two path segments (`marketplace.ts` lines 292-304). Kimi therefore consumes this registry from a local clone: `/plugins marketplace <clone>/.kimi-plugin/marketplace.json` (Tier 1, verified 2026-09-03).

### No subdirectory installs

`/tree/<ref>` consumes its entire tail as a git ref (`packages/agent-core-v2/src/app/plugin/source.ts` lines 44-98), and codeload returns the whole-repo archive, so a GitHub URL cannot target one plugin directory (Tier 1, verified 2026-09-03). The Kimi lane is a local clone with absolute paths: `source.ts` lines 30-36 throw "Plugin root must be an absolute path" on a relative one (Tier 1, verified 2026-09-03).

### Per-plugin manifest

The name must match `^[a-z0-9][a-z0-9_-]{0,63}$` (`PLUGIN_NAME_REGEX`, `types.ts` line 196): periods rejected, the second harness behind the catalog id intersection (Tier 1, verified 2026-09-03).

- `skills` is mandatory. With `skills` absent Kimi does not fall back to `skills/`; it looks for a root `SKILL.md` and sets `rootSkillFallback` (Tier 1, source: `manifest.ts` lines 100-108, verified 2026-09-03), yielding zero skills. The gate asserts the key.
- `mcpServers` is an inline server map keyed by server name, not a path. The generator reads the shared `mcp.json` and inlines its `mcpServers` value; Kimi's zod schema strips the non-standard `alwaysLoad` key rather than erroring (Tier 1, verified 2026-09-03).
- `author` is read by `readAuthor` (`manifest.ts` lines 511-518) as `string | {name?, email?}`: no `url` field, so the generated value carries name only.
- `interface` accepts `displayName`, `shortDescription`, `longDescription`, `developerName`, `websiteURL`; the generated manifests emit the first two.

### Install commands

From a local clone (Tier 1, sources: `source.ts` and `marketplace.ts`, verified 2026-09-03):

- `/plugins marketplace <abs-clone>/.kimi-plugin/marketplace.json`
- `/plugins install <abs-clone>/plugins/<plugin>`

## Per-skill install with gh skill

`gh skill` is built into the GitHub CLI and is in preview: the command help states "Working with agent skills in the GitHub CLI is in preview and subject to change without notice" (Tier 1, source: `gh skill --help` on this machine, verified). Installed version: `gh version 2.108.0 (2026-12-16)` (Tier 1, source: `gh --version`, verified).

### Discovery conventions

`gh skill publish --help` enumerates exactly four conventions (Tier 1, source: `gh skill publish --help`, verified):

- `skills/*/SKILL.md`
- `skills/{scope}/*/SKILL.md`
- `*/SKILL.md` at root level
- `plugins/{scope}/skills/*/SKILL.md`

`gh skill install --help` states discovery follows the agentskills.io `skills/*/SKILL.md` convention "including when the `skills/` directory is nested under a prefix", and that an exact repository path "avoids a full tree traversal of the repository" (Tier 1, source: `gh skill install --help`, verified). The traversal shortcut matters for a repository with 330 skills.

### Publish validation

Validation checks, from the help text (Tier 1, source: `gh skill publish --help`, verified):

- Skill names match the strict agentskills.io naming rules.
- Each skill name matches its directory name.
- Required frontmatter fields `name` and `description` are present.
- `allowed-tools` is a string, not an array.
- Install metadata `metadata.github-*` is stripped.

### Dry-run result, 2026-12-19

Run 2026-12-19 against commit `79298a31495a03169f29f7f7eeb0f04392ae250b` at `releaseVersion` 3.0.0, when the tree held 320 skills in 20 plugins. The rerun used a clean extracted copy of that commit, an isolated empty `HOME`, and the canonical GitHub remote. Same-date rulesets API evidence showed active branch rulesets only and no tag ruleset. Installed version: `gh version 2.108.0 (2026-12-16)` (Tier 1, source: `gh --version`, verified).
The abridged output is in `docs/specs/install-proof.md`; the shape:

Command: `gh skill publish --dry-run` from the repository root (Tier 1, source: local execution, verified).

- Exit code: 0.
- Skills discovered: 320, all under the `[plugins]` label, matching the 320 `plugins/<module>/skills/<slug>/` directories on disk.
- Warnings: 321 total warnings in that environment, comprising 320 per-skill warnings of type `recommended field missing: license`, one per skill, plus one repository-level warning of type `no active tag protection rulesets found`.
- Final line: "Dry run complete. Use without --dry-run to publish."
The current plugin and skill set is in `catalog/plugins.json` and the generated
`docs/specs/skill-index.md`.

### License decision

The tree carries no blanket per-skill `license` frontmatter field, and this is deliberate:

- The skill tree has mixed provenance. Third-party attribution lives in `licenses/NOTICE`.
- A uniform value would misstate the provenance of adapted skills.
- `license` is optional in the Agent Skills specification (Tier 1, source: https://agentskills.io/specification, verified).

The 320 per-skill license warnings from that run are advisory and do not fail the run.

## Hermes Agent plugins

Hermes discovers a plugin directory by a root `plugin.yaml` and imports its `__init__.py`; `register(ctx)` then calls `ctx.register_skill(name, path, description)` for each `skills/<slug>/SKILL.md`. Registered skills are read-only, namespaced `<plugin>:<slug>`, listed in the skill index while the plugin is enabled, and never copied into `~/.hermes/skills/` (Tier 1, source: NousResearch/hermes-agent `hermes_cli/plugins_content.py` and `hermes_cli/plugins_discovery.py` at `6337f1f22fe282636165c24568fa6da018653d30`, verified 2026-10-30).

Hermes also reads a root Agent Plugins `plugin.json`, but this tree does not ship one. Codex resolves a root `plugin.json` with an Agent Plugins `$schema` before any dotdir manifest, and Cursor treats it as a second format, so a root manifest would bring back the surface retired on 2026-09-03. Hermes discovery skips `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, and `.kimi-plugin/` (`_FOREIGN_HARNESS_MANIFEST_DIRS` in `hermes_cli/plugins_discovery.py`), so the native pair coexists with the other marketplace surfaces (Tier 1, same source, verified 2026-10-30).

There is no registry file. Each plugin installs from its subdirectory with `hermes plugins install gosuda/The-Dalcom-Skills/plugins/<id> --enable`, and the installer clones only that folder. Plugins are opt-in: discovery lists them, and nothing loads until the plugin is in `plugins.enabled` (Tier 2, source: https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins, verified 2026-10-30).

`plugin.yaml` carries `name`, `version`, `description`, `author`, `manifest_version: 2`, `license`, `homepage`, and `tags`, each scalar written as a JSON string so YAML reads it double-quoted. `__init__.py` is byte-identical across plugins and imports only the standard library (`json`, `pathlib`, and `typing`); it reads each description with the closed scalar grammar that `check-skill-frontmatter.py` enforces. The `mcp.json` in `dstack-core` is not registered for Hermes: the native plugin API has no MCP registration, and the file uses the Claude Code shape rather than the portable one.

Install proof, run 2026-10-30 against hermes-agent `6337f1f2` with a throwaway `HERMES_HOME` (Tier 1, verified):

- With all 22 plugins enabled, discovery registered 304 skills under 22 namespaces, each with a non-empty description. With none enabled, it registered zero.
- `hermes plugins install file://<clone>#plugins/dstack-writing --enable` cloned the subdirectory, ran admission, and enabled the plugin. `skill_view("dstack-writing:humanizer-korean-plain")` then returned the skill with its sibling banner and its `references/` files.
- The install-time security scan (`tools/plugin_guard.py`) reads every Markdown file as if it were executable. Twelve plugins scan `safe`. Nine scan `caution`, mostly on backtick spans that start with `!`, such as Rust macros, which match its `inline_shell_exec` pattern; a caution plugin installs after one confirmation, or with `--force`.
- `dstack-native` scans `dangerous` and cannot be installed into Hermes. Its findings are teaching examples: `../../etc/passwd` path-traversal cases, `strace` output that opens `/etc/passwd`, `sudo ldconfig`, and Go configuration tables. `--force` does not override a dangerous verdict. The examples stay, because rewriting correct security material to pass a pattern scanner would remove what the skills teach; use `dstack-native` from the other supported surfaces or `gh skill install` until the scanner treats Markdown examples as inert.

## Antigravity

Google Antigravity (`agy`) plugin support (Tier 2, source: web search against antigravity.google docs and the agy-customizations skill reference, probable).

### Registry file

The registry is `.antigravity-plugin/marketplace.json` at the repository root. Source paths use `./plugins/<module>` and resolve against the directory containing `.antigravity-plugin/`, which is the repository root (same convention as Claude Code and Cursor).

### Per-plugin manifest

`.antigravity-plugin/plugin.json`, validated against `https://antigravity.google/schemas/v1/plugin.json`. The manifest declares `name`, `displayName`, `version`, `description`, `author`, `homepage`, `repository`, `license`, and `keywords`. Skills default to `skills/`, so the generated manifests omit the key. `mcpServers` is declared as `"./mcp.json"` for plugins shipping the dotless file (currently only `dstack-core`).

### Install commands

- `agy plugin install https://github.com/<owner>/<repo>` (whole repository).
- `agy plugin install <plugin>@<marketplace>` (from a registered marketplace).
- `agy plugin install ./<local-path>` (local directory).

## omp

omp (oh-my-pi) plugin marketplace support (Tier 2, source: omp 19.4.2 bundled documentation `omp://marketplace.md` and `omp://skills/authoring-marketplaces.md`, verified 2026-12-04).

### Registry file

The registry is `.omp-plugin/marketplace.json` at the repository root. omp reads `.omp-plugin/marketplace.json` first and falls back to `.claude-plugin/marketplace.json`, so the omp registry wins when both exist (Tier 2, source: authoring-marketplaces, verified). The required fields are `name`, `owner.name`, and `plugins`; each entry requires `name` and `source`. A name holds only ASCII letters, digits, hyphens, and dots, starts and ends with a letter or digit, and holds at most 64 characters. A `./plugins/<module>` source resolves from the repository root, and omp rejects a path that leaves the root (Tier 2, same source, verified). Each entry carries `description`, `version`, `author`, `homepage`, `license`, `keywords`, and `category`; `metadata` carries `description` and `version`.

### Per-plugin manifest

`.omp-plugin/plugin.json`. omp reads `.omp-plugin/plugin.json` before `.claude-plugin/plugin.json` when it resolves `mcpServers`, and a declared `mcpServers` replaces the default dotted `.mcp.json` (Tier 2, source: authoring-marketplaces, verified). The manifest declares `name`, `version`, `description`, `author`, `homepage`, `repository`, `license`, and `keywords`. It declares `mcpServers` as `"./mcp.json"` for plugins that ship the dotless file (currently only `dstack-core`). Skills default to `skills/<name>/SKILL.md`, one level deep, so the manifest omits `skills`. omp has no output-style component, so the manifest omits `outputStyles`. omp reads `skills` and `commands` path remaps from `.claude-plugin/plugin.json` only; this tree uses neither remap (Tier 2, source: authoring-marketplaces, verified).

### Install commands

- `omp plugin marketplace add <owner>/<repo>` adds the registry. Inside a session, `/marketplace add <owner>/<repo>` does the same.
- `omp plugin install <plugin>@dstack` installs one plugin at user scope. `--scope project` installs it for one project.
- `/reload-plugins` loads new skills into a running session.
- omp loads a plugin skill under its bare slug. Invoke it as `/skill:<slug>` (Tier 2, source: `omp://skills.md`, verified).
- User-scope state lives in `~/.omp/marketplaces.json` and `~/.omp/plugins/installed_plugins.json` (Tier 1, source: local install run, verified 2026-12-04).

## Devin plugins

Devin plugin support verified 2026-12-13 against the official plugin and plugin-MCP documentation (Tier 2, sources: https://docs.devin.ai/cli/extensibility/plugins/overview and https://docs.devin.ai/product-guides/plugin-mcp-setups, verified).

### Per-plugin manifest

`.devin-plugin/plugin.json` describes one plugin. Only `name` is required; the generated manifests also carry `version` and `description`. Skills are ordinary `skills/<slug>/SKILL.md` directories at the plugin root, so the manifest declares no skills path (Tier 2, source: plugin overview, verified).

Devin treats one repository or one `git-subdir` folder as one plugin. This repository is both: the root `.devin-plugin/plugin.json` is a meta-plugin whose `requiredPlugins` list names every `./plugins/<plugin>` directory, and each subdirectory remains independently installable. Install the whole tree with `devin plugins install gosuda/The-Dalcom-Skills --yes`; select one module with the fragment form `devin plugins install gosuda/The-Dalcom-Skills#plugins/<plugin>`. Passing `--yes` accepts the install prompt non-interactively. Devin CLI 3000.17.16 confirms both the fragment form and `--yes` in `devin plugins install --help` (Tier 1, source: local command run 2026-12-13, verified). Without `--local`, the CLI records the install in the user's personal manifest in Devin Cloud, so the same plugins load in cloud sessions (Tier 2, source: plugin overview, verified).

### MCP configuration

Devin reads root `.mcp.json` by default. Its manifest `mcpServers` field also accepts one declaration-file path, a path list, an exclusive path object, or an inline server map. This tree ships dotless `mcp.json` for the other harnesses, so the renderer's conditional declaration, added only when a plugin ships `mcp.json`, is `"mcpServers": "mcp.json"` in `.devin-plugin/plugin.json`; the alternative would be a second copy of the same server definition. Plugin MCP configuration may use `${NAME}` credential placeholders and must not carry an OAuth client secret (Tier 2, source: plugin overview and plugin MCP documentation, verified).

Devin has no output-style component. The `output-styles/` tree remains declared only in the Claude Code manifest.

## Repository layout

The layout verified 2026-12-13 satisfies all nine surfaces from one tree (Tier 1, source: repository files and `catalog/plugins.json`; nine-surface shape verified 2026-12-13):

Snapshot of the generated layout, not a release contract:

```
.
├── .claude-plugin/marketplace.json      # Claude Code: 20 entries, ./plugins/<module>
├── .codex-plugin/marketplace.json       # Codex format, forward-compat (Codex reads .claude-plugin/)
├── .cursor-plugin/marketplace.json      # Cursor: 20 entries, ./plugins/<module>
├── .grok-plugin/marketplace.json        # Grok: 20 entries, {type: local, path}
├── .kimi-plugin/marketplace.json        # Kimi: 20 entries, ../plugins/<module>
├── .antigravity-plugin/marketplace.json # AGY: 20 entries, ./plugins/<module>
├── .omp-plugin/marketplace.json         # omp: 20 entries, ./plugins/<module>
├── .devin-plugin/plugin.json            # Devin root meta-plugin, requires all 20 modules
├── plugins/
│   └── <module>/                        # 20 modules
│       ├── .claude-plugin/plugin.json   # Claude Code manifest
│       ├── .codex-plugin/plugin.json    # Codex Legacy manifest
│       ├── .cursor-plugin/plugin.json   # Cursor manifest, identity only
│       ├── .grok-plugin/plugin.json     # Grok manifest
│       ├── .kimi-plugin/plugin.json     # Kimi manifest, skills declared
│       ├── .antigravity-plugin/plugin.json  # AGY manifest
│       ├── .omp-plugin/plugin.json      # omp manifest, mcpServers declared
│       ├── .devin-plugin/plugin.json    # Devin manifest, mcpServers declared
│       ├── plugin.yaml                  # Hermes Agent manifest
│       ├── __init__.py                  # Hermes Agent register(), registers skills/
│       ├── mcp.json                     # optional; only dstack-core ships one
│       └── skills/<slug>/SKILL.md       # 330 skills total; see the generated docs/specs/skill-index.md
├── catalog/                             # registry and membership data
├── scripts/                             # dependency-free Node ESM and stdlib Python
├── Justfile                             # render, check, validate-skills, verify
└── .pre-commit-config.yaml              # gate hooks, run by prek
```

Why this shape works for each surface:

- Claude Code reads `.claude-plugin/marketplace.json`; each `./plugins/<module>` source resolves from the repository root; skills are discovered one level deep.
- Codex reads `.claude-plugin/marketplace.json` (its candidate list holds no `.codex-plugin/` entry); the active entries Codex reads there use string sources `"./plugins/<module>"` (with `policy` and `category`); the object form appears only in the separate forward-compatible `.codex-plugin/marketplace.json`, which the Codex candidate list does not read. Each plugin resolves through `.codex-plugin/plugin.json` in Legacy format, first in `DISCOVERABLE_PLUGIN_MANIFEST_PATHS`.
- Cursor reads `.cursor-plugin/marketplace.json` with the same relative sources, and would walk each `skills/` root recursively if nested skills ever appear; its manifest declares no `mcpServers` (dotless file relies on Cursor default; see open question 4).
- Grok reads `.grok-plugin/marketplace.json` with `{"type": "local", "path": "./plugins/<module>"}` sources resolving against the marketplace root.
- Kimi reads `.kimi-plugin/marketplace.json` from a local clone; each `../plugins/<module>` source resolves against the registry's own directory.
- Antigravity reads `.antigravity-plugin/marketplace.json`; each `./plugins/<module>` source resolves from the repository root; skills default to `skills/`.
- omp reads `.omp-plugin/marketplace.json` before `.claude-plugin/marketplace.json`; each `./plugins/<module>` source resolves from the repository root; an `.omp-plugin/plugin.json` points `mcpServers` at the dotless `mcp.json` only when its plugin ships that file (currently only `dstack-core`); skills load one level deep under `skills/`.
- Devin installs the repository root as a meta-plugin, follows each relative `requiredPlugins` entry into `plugins/<module>`, reads that module's `.devin-plugin/plugin.json`, loads ordinary one-level `skills/<slug>/SKILL.md` directories, and follows the module manifest's conditional `mcpServers` declaration, where present (`dstack-core`), to the shared dotless `mcp.json`. Each `plugins/<module>` directory also remains directly installable as a `git-subdir` plugin.
- Hermes Agent installs each `plugins/<module>` directory on its own, reads `plugin.yaml`, and imports `__init__.py` (standard library only: `json`, `pathlib`, `typing`), which registers every `skills/<slug>/SKILL.md` as `<module>:<slug>`.
- `gh skill` discovers the fourth convention `plugins/{scope}/skills/*/SKILL.md`, so per-skill install works without any manifest.

## Toolchain set

The table readings were taken 2026-09-03 (harness-surface rows re-verified that day; the remaining rows below are unchanged since 2026-09-01). Live CI pins in `.github/workflows/ci.yml` are configuration in this tree, stated separately in the Node pin row and Notes below, not dated local readings. The dated `Current` values preserve what the readings showed then.

| Tool | Pin or line | Current | Released | End of support | Source and tier |
|---|---|---|---|---|---|
| Node.js | pinned `26.15.0` in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | 26.15.0 | | | (Tier 1, source: `.github/workflows/ci.yml`, verified) |
| Node.js, this machine | none | v26.8.1, Current, not LTS; line 26 becomes LTS 2026-10-28 | | | (Tier 1, source: `node --version`, verified 2026-09-03; Tier 3, source: endoflife.date, probable) |
| Python | 3.14 was the project line in the 2026-09-03 reading | 3.14.7 | 2026-08-05 | 2030-10-31 | (Tier 3, source: https://endoflife.date/api/v1/products/python/, probable) |
| Python, this machine | | 3.14.7, equals current in that reading | | | (Tier 1, source: `python3 --version`, verified) |
| prek | gate runner | 0.5.1 | | | (Tier 1, source: `prek --version`, verified 2026-09-03; release notes not re-read) |
| pre-commit/pre-commit-hooks | pinned v6.0.0 | v6.0.0, equals latest | 2025-08-09 | | (Tier 2, source: https://github.com/pre-commit/pre-commit-hooks/releases, verified) |
| tombi-toml/tombi-pre-commit | pinned v1.5.0 | v1.5.0, not a prerelease | 2026-08-29 | | (Tier 2, source: https://github.com/tombi-toml/tombi-pre-commit/releases, verified) |

Notes:

- prek is the only gate runner: the Justfile `check` task calls `prek run --all-files` (Tier 1, source: repository files, verified).
- tombi hook ids `tombi-lint` and `tombi-format` are byte-identical in `.pre-commit-hooks.yaml` at tags v1.1.3 and v1.5.0, so the pin raise changes no hook interface (Tier 1, source: raw.githubusercontent.com at both tags, verified).
- Earlier README wording, not a current fact: "There is no package manager here. Every script is dependency-free Node ESM or standard-library Python.", and the maintainer rules bar package-registry publication. Within audit scope, an import audit agrees: every `scripts/*.mjs` import resolves to a `node:` builtin or `./plugin-surfaces.mjs`, and `scripts/sync-baseline.py` imports only `__future__`, `argparse`, `sys`, `pathlib`; the audit does not cover CI-installed tooling (Node, uv/Python, prek, just setup) in `.github/workflows/ci.yml` or plugin scripts outside the audited `scripts/` set; the rendered Hermes `__init__.py` imports only the standard library (`json`, `pathlib`, `typing`) (Tier 1, source: README, CONTRIBUTING.md, and scripts imports, verified).
- CI runs on depot-ubuntu-24.04-4 with a 15-minute timeout. The workflow pins Node 26.15.0, uv 0.13.13, Python 3.15, and just 4.0.0. The repository has no package-manager manifest and no `engines` field.

## Open questions

1. Cursor marketplace entry `source`: does the parser reject a bare `.` (the marketplace root itself)? The docs reject `..` and absolute paths but say nothing about `.`. Attempted at Tier 2 (full plugins reference, plugin-template README) and web search. Cursor's parser is not public, so this needs a live probe against Cursor 2.5 or later.
2. Claude Code and an unknown `policy` entry field: `policy` in `.claude-plugin/marketplace.json` entries is schema-valid and honored by Codex's path-agnostic parser, but not verified against Claude Code's runtime loader, which may warn. If it warns, drop the key from `renderClaudeMarketplace` and accept Codex's `ON_INSTALL` default.
3. Cursor marketplace source parsing. The open question is client parsing, not the merge. `docs/specs/install-proof.md` records that the registry reached the default branch at `31d7c15c`; Cursor's own parse of the current registry remains untested because the local cache still holds the feature-branch entry, and `cursor-agent plugin marketplace add` accepts a git repository URL only and rejects a local path (recorded verbatim there). The registry itself is generated to the documented schema and gated by `check-plugin-surfaces`.
4. Cursor's MCP file shape: the docs name `mcp.json` as the default MCP path but do not state whether the `mcpServers` wrapper object or a bare server map is expected. Needs a live probe against Cursor 2.5 or later. Fallback if it fails: declare `"mcpServers": "./mcp.json"` in the Cursor manifest for plugins shipping `mcp.json`. No such declaration is emitted today; `renderCursorPluginManifest` emits no `mcpServers` key, conditionally or otherwise.

Two questions from the first draft are now closed against the tree rather than left open. Node carries no `engines` or package-manifest pin. For Claude Code, `plugins/dstack-core/.claude-plugin/plugin.json` declares `"mcpServers": "./mcp.json"`. This declaration shows the configured path and does not by itself prove verified runtime loading of the shared MCP file.
