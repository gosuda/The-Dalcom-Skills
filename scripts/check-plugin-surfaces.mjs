#!/usr/bin/env node
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import {
  HERMES_UNAVAILABLE_PLUGINS,
  ROOT,
  loadCatalog,
  skillRows,
} from "./plugin-surfaces.mjs";

const catalog = loadCatalog();
const errors = [];
const ids = catalog.entries.map((entry) => entry.id);

const RETIRED = [
  "catalog/packages.json",
  "catalog/provenance-rows.json",
  "catalog/skill-membership.json",
  "package.json",
  "package-lock.json",
  "registry-preflight.json",
  "scripts/assemble-packages.mjs",
  "scripts/check-distribution.mjs",
  "scripts/check-package-provenance.mjs",
  "scripts/check-package-surfaces.mjs",
  "scripts/pack-packages.mjs",
  "scripts/package-surfaces.mjs",
  "scripts/render-distribution.mjs",
  "scripts/render-package-provenance.mjs",
  "scripts/render-package-surfaces.mjs",
  "scripts/skill-membership.mjs",
  "scripts/sync-outline-skills.mjs",
  "skills",
  "packages",
  ".agents",
  ".agents/plugins/marketplace.json",
  ...ids.map((id) => `plugins/${id}/package.json`),
  ...ids.map((id) => `plugins/${id}/PROVENANCE.md`),
  ...ids.map((id) => `plugins/${id}/plugin.json`),
];
for (const path of RETIRED)
  if (existsSync(join(ROOT, path))) errors.push(`retired surface present: ${path}`);

const onDisk = readdirSync(join(ROOT, "plugins"), { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .map((d) => d.name)
  .sort();
const missing = ids.filter((id) => !onDisk.includes(id));
const extra = onDisk.filter((id) => !ids.includes(id));
if (missing.length) errors.push(`catalog entries without a directory: ${missing.join(", ")}`);
if (extra.length) errors.push(`plugin directories without a catalog entry: ${extra.join(", ")}`);
const tiered = ids.filter((id) => id.endsWith("-advanced"));
if (tiered.length) errors.push(`plugin id names a tier, not a job: ${tiered.join(", ")}`);

const devinRootPath = join(ROOT, ".devin-plugin/plugin.json");
if (!existsSync(devinRootPath)) {
  errors.push("missing root .devin-plugin/plugin.json");
} else {
  const rootDevin = JSON.parse(readFileSync(devinRootPath, "utf8"));
  if (rootDevin.name !== catalog.marketplace_name)
    errors.push("root .devin-plugin/plugin.json name does not match marketplace_name");
  if (rootDevin.version !== catalog.releaseVersion)
    errors.push(
      `root .devin-plugin/plugin.json version is ${JSON.stringify(rootDevin.version)}, catalog releaseVersion is ${catalog.releaseVersion}`,
    );
  if (!Array.isArray(rootDevin.skills) || rootDevin.skills.length !== 0)
    errors.push("root .devin-plugin/plugin.json must disable direct skill loading with skills []");
  const expectedRequired = ids.map((id) => `./plugins/${id}`);
  if (JSON.stringify(rootDevin.requiredPlugins) !== JSON.stringify(expectedRequired))
    errors.push("root .devin-plugin/plugin.json requiredPlugins does not list every catalog plugin in order");
  if ("mcpServers" in rootDevin)
    errors.push("root .devin-plugin/plugin.json must not declare MCP servers");
}

const DOTDIRS = [
  ".claude-plugin",
  ".codex-plugin",
  ".cursor-plugin",
  ".grok-plugin",
  ".kimi-plugin",
  ".antigravity-plugin",
  ".omp-plugin",
  ".devin-plugin",
];
function findNestedSkillFiles(skillDir, prefix = "") {
  const found = [];
  for (const child of readdirSync(skillDir, { withFileTypes: true })) {
    if (!child.isDirectory()) continue;
    const rel = prefix ? `${prefix}/${child.name}` : child.name;
    const childDir = join(skillDir, child.name);
    if (existsSync(join(childDir, "SKILL.md"))) found.push(rel);
    found.push(...findNestedSkillFiles(childDir, rel));
  }
  return found;
}

let skillTotal = 0;
const skillOwners = new Map();
for (const entry of catalog.entries) {
  const skills = skillRows(entry);
  skillTotal += skills.length;
  if (!skills.length) errors.push(`${entry.id}: no skills`);
  const manifests = {};
  for (const dotdir of DOTDIRS) {
    const manifestPath = join(ROOT, entry.directory, dotdir, "plugin.json");
    if (!existsSync(manifestPath)) {
      errors.push(`${entry.id}: missing ${dotdir}/plugin.json`);
      continue;
    }
    manifests[dotdir] = JSON.parse(readFileSync(manifestPath, "utf8"));
    if (manifests[dotdir].name !== entry.id)
      errors.push(
        `${entry.id}: ${dotdir}/plugin.json name is ${manifests[dotdir].name}, catalog id is ${entry.id}`,
      );
    if (manifests[dotdir].version !== catalog.releaseVersion)
      errors.push(
        `${entry.id}: ${dotdir}/plugin.json version is ${JSON.stringify(manifests[dotdir].version)}, catalog releaseVersion is ${catalog.releaseVersion}`,
      );
  }
  if (manifests[".codex-plugin"] && "$schema" in manifests[".codex-plugin"])
    errors.push(`${entry.id}: .codex-plugin/plugin.json must not declare $schema`);
  if (manifests[".kimi-plugin"] && !manifests[".kimi-plugin"].skills)
    errors.push(`${entry.id}: .kimi-plugin/plugin.json must declare skills`);
  const devin = manifests[".devin-plugin"];
  const mcpPath = join(ROOT, entry.directory, "mcp.json");
  if (devin) {
    if (devin.description !== entry.description)
      errors.push(`${entry.id}: .devin-plugin/plugin.json description does not match the catalog`);
    if (existsSync(mcpPath)) {
      if (devin.mcpServers !== "mcp.json")
        errors.push(`${entry.id}: .devin-plugin/plugin.json must declare mcpServers "mcp.json"`);
    } else if ("mcpServers" in devin)
      errors.push(`${entry.id}: .devin-plugin/plugin.json declares mcpServers without mcp.json`);
  }
  if (existsSync(mcpPath))
    for (const dotdir of [".codex-plugin", ".grok-plugin", ".omp-plugin"]) {
      const manifest = manifests[dotdir];
      if (manifest && manifest.mcpServers !== "./mcp.json")
        errors.push(
          `${entry.id}: ${dotdir}/plugin.json must declare mcpServers "./mcp.json"`,
        );
    }
  for (const file of ["plugin.yaml", "__init__.py"])
    if (!existsSync(join(ROOT, entry.directory, file)))
      errors.push(`${entry.id}: missing Hermes ${file}`);
  const hermesManifest = join(ROOT, entry.directory, "plugin.yaml");
  if (existsSync(hermesManifest)) {
    const hermesText = readFileSync(hermesManifest, "utf8");
    const name = /^name: (.*)$/m.exec(hermesText);
    if (!name || JSON.parse(name[1]) !== entry.id)
      errors.push(`${entry.id}: plugin.yaml name does not match the catalog id`);
    const version = /^version: (.*)$/m.exec(hermesText);
    let parsedVersion;
    if (version) {
      try {
        parsedVersion = JSON.parse(version[1]);
      } catch {
        parsedVersion = version[1];
      }
    }
    if (!version || parsedVersion !== catalog.releaseVersion)
      errors.push(
        `${entry.id}: plugin.yaml version is ${version ? JSON.stringify(parsedVersion) : "missing"}, catalog releaseVersion is ${catalog.releaseVersion}`,
      );
  }
  const skillsDir = join(ROOT, entry.directory, "skills");
  if (existsSync(join(skillsDir, "SKILL.md")))
    errors.push(`${entry.id}: off-layout SKILL.md at skills/SKILL.md never loads`);
  for (const slug of skills) {
    const owners = skillOwners.get(slug) ?? [];
    owners.push(entry.id);
    skillOwners.set(slug, owners);
    const skillDir = join(skillsDir, slug);
    if (!existsSync(join(skillDir, "SKILL.md")))
      errors.push(`${entry.id}/${slug}: missing SKILL.md`);
    if (existsSync(skillDir)) {
      for (const rel of findNestedSkillFiles(skillDir))
        errors.push(`${entry.id}/${slug}: nested SKILL.md at ${rel}/ never loads`);
    }
  }
}

for (const [slug, owners] of skillOwners) {
  if (owners.length > 1)
    errors.push(`duplicate skill owner: ${slug} owned by ${owners.join(", ")}`);
}

for (const registry of [
  ".claude-plugin/marketplace.json",
  ".codex-plugin/marketplace.json",
  ".cursor-plugin/marketplace.json",
  ".grok-plugin/marketplace.json",
  ".kimi-plugin/marketplace.json",
  ".antigravity-plugin/marketplace.json",
  ".omp-plugin/marketplace.json",
]) {
  const path = join(ROOT, registry);
  if (!existsSync(path)) {
    errors.push(`missing registry: ${registry}`);
    continue;
  }
  const parsed = JSON.parse(readFileSync(path, "utf8"));
  if (parsed.plugins.length !== ids.length)
    errors.push(`${registry}: ${parsed.plugins.length} plugins, catalog has ${ids.length}`);
  const kimi = registry === ".kimi-plugin/marketplace.json";
  const codex = registry === ".codex-plugin/marketplace.json";
  if (
    registry === ".cursor-plugin/marketplace.json" ||
    registry === ".omp-plugin/marketplace.json"
  ) {
    if (parsed.metadata?.version !== catalog.releaseVersion)
      errors.push(
        `${registry}: metadata.version is ${JSON.stringify(parsed.metadata?.version)}, catalog releaseVersion is ${catalog.releaseVersion}`,
      );
  }
  const prefix = kimi ? "../plugins/" : "./plugins/";
  for (const plugin of parsed.plugins) {
    const label = kimi ? plugin.id : plugin.name;
    const source = typeof plugin.source === "string" ? plugin.source : plugin.source?.path;
    if (!source?.startsWith(prefix))
      errors.push(`${registry}: ${label} source is not a repository path`);
    if (!codex && plugin.version !== catalog.releaseVersion)
      errors.push(
        `${registry}: ${label} version is ${JSON.stringify(plugin.version)}, catalog releaseVersion is ${catalog.releaseVersion}`,
      );
  }
}

const RELEASE_STATEMENTS = [
  {
    file: "README.md",
    pattern: /`releaseVersion`, currently ([^,\s]+),/,
  },
  {
    file: "CONTRIBUTING.md",
    pattern: /`releaseVersion` in `catalog\/plugins\.json`, currently `([^`]+)`\./,
  },
];
for (const { file, pattern } of RELEASE_STATEMENTS) {
  const path = join(ROOT, file);
  if (!existsSync(path)) {
    errors.push(`${file}: missing file for releaseVersion statement check`);
    continue;
  }
  const lines = readFileSync(path, "utf8").split(/\r?\n/);
  const matchIndex = lines.findIndex((line) => pattern.test(line));
  if (matchIndex === -1) {
    errors.push(`${file}: missing releaseVersion statement`);
    continue;
  }
  const found = pattern.exec(lines[matchIndex])[1];
  if (found !== catalog.releaseVersion)
    errors.push(
      `${file}:${matchIndex + 1}: releaseVersion statement is ${found}, catalog releaseVersion is ${catalog.releaseVersion}`,
    );
}

const expectedHermesUnavailable = [...HERMES_UNAVAILABLE_PLUGINS].sort();
const installShPath = join(ROOT, "install.sh");
if (!existsSync(installShPath)) {
  errors.push("install.sh: missing installer script");
} else {
  const installSh = readFileSync(installShPath, "utf8");
  const shMatch = /^hermes_unavailable_plugins=\(([^)]*)\)$/m.exec(installSh);
  const shList = shMatch ? shMatch[1].trim().split(/\s+/).filter(Boolean).sort() : null;
  if (JSON.stringify(shList) !== JSON.stringify(expectedHermesUnavailable))
    errors.push(
      `install.sh: hermes_unavailable_plugins is ${JSON.stringify(shList)}, expected ${JSON.stringify(expectedHermesUnavailable)}`,
    );
}
const installPs1Path = join(ROOT, "install.ps1");
if (!existsSync(installPs1Path)) {
  errors.push("install.ps1: missing installer script");
} else {
  const installPs1 = readFileSync(installPs1Path, "utf8");
  const psMatch = /^\s*\$hermesUnavailablePlugins\s*=\s*@\(([^)]*)\)$/m.exec(installPs1);
  const psList = psMatch
    ? [...psMatch[1].matchAll(/'([^']+)'/g)].map((m) => m[1]).sort()
    : null;
  if (JSON.stringify(psList) !== JSON.stringify(expectedHermesUnavailable))
    errors.push(
      `install.ps1: $hermesUnavailablePlugins is ${JSON.stringify(psList)}, expected ${JSON.stringify(expectedHermesUnavailable)}`,
    );
}
for (const pluginId of expectedHermesUnavailable) {
  const readmePath = join(ROOT, "plugins", pluginId, "README.md");
  if (existsSync(readmePath) && readFileSync(readmePath, "utf8").includes("hermes plugins install"))
    errors.push(
      `plugins/${pluginId}/README.md: must not advertise 'hermes plugins install' for a Hermes-unavailable plugin`,
    );
}
if (errors.length) {
  process.stderr.write(`${errors.map((e) => `  ${e}`).join("\n")}\n`);
  process.exit(1);
}
process.stdout.write(
  `plugin surfaces ok: ${ids.length} plugins, ${skillTotal} skills\n`,
);
