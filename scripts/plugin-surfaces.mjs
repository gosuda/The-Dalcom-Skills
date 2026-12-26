import { existsSync, readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const CLAUDE_PLUGIN_SCHEMA =
  "https://json.schemastore.org/claude-code-plugin-manifest.json";
const CLAUDE_MARKETPLACE_SCHEMA =
  "https://json.schemastore.org/claude-code-marketplace.json";
const SEMVER_RE =
  /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*)?(?:\+[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*)?$/;

function validateReleaseVersion(value) {
  if (value === undefined || value === null)
    throw new Error("missing required releaseVersion in catalog/plugins.json");
  if (typeof value !== "string")
    throw new Error(
      `invalid releaseVersion ${JSON.stringify(value)} in catalog/plugins.json: expected a non-empty semver string`,
    );
  if (!value.trim())
    throw new Error(
      "empty releaseVersion in catalog/plugins.json: expected a non-empty semver string",
    );
  if (!SEMVER_RE.test(value))
    throw new Error(
      `invalid releaseVersion ${JSON.stringify(value)} in catalog/plugins.json: expected valid semver`,
    );
}

export function loadCatalog(root = ROOT) {
  const catalog = JSON.parse(
    readFileSync(join(root, "catalog/plugins.json"), "utf8"),
  );
  if (catalog.schema !== "odin-plugin-catalog/v1")
    throw new Error(`unexpected catalog schema: ${catalog.schema}`);
  validateReleaseVersion(catalog.releaseVersion);
  const seen = new Set();
  catalog.entries.forEach((entry, i) => {
    if (entry.index !== i + 1)
      throw new Error(`${entry.id}: index ${entry.index} out of order at ${i + 1}`);
    if (seen.has(entry.id)) throw new Error(`duplicate plugin id: ${entry.id}`);
    seen.add(entry.id);
    if (entry.directory !== `plugins/${entry.id}`)
      throw new Error(`${entry.id}: directory must be plugins/${entry.id}`);
    if (
      !/^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(entry.id) ||
      entry.id.length > 64 ||
      entry.id.includes("--")
    )
      throw new Error(`${entry.id}: invalid plugin name`);
  });
  return catalog;
}

const author = (catalog) => ({
  name: catalog.owner.name,
  url: catalog.owner.url,
});

const hasMcp = (entry) => existsSync(join(ROOT, entry.directory, "mcp.json"));

export function renderClaudePluginManifest(catalog, entry) {
  const manifest = {
    $schema: CLAUDE_PLUGIN_SCHEMA,
    name: entry.id,
    displayName: entry.display_name,
    version: catalog.releaseVersion,
    description: entry.description,
    author: author(catalog),
    homepage: entry.homepage,
    repository: catalog.repository,
    license: catalog.license,
    keywords: entry.tags,
  };
  if (hasMcp(entry)) manifest.mcpServers = "./mcp.json";
  if (existsSync(join(ROOT, entry.directory, "output-styles")))
    manifest.outputStyles = "./output-styles";
  return manifest;
}

export function renderCodexPluginManifest(catalog, entry) {
  const manifest = {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
    keywords: entry.tags,
    author: author(catalog),
  };
  if (hasMcp(entry)) manifest.mcpServers = "./mcp.json";
  manifest.interface = {
    displayName: entry.display_name,
    shortDescription: entry.description,
    category: entry.category,
  };
  return manifest;
}

export function renderCursorPluginManifest(catalog, entry) {
  return {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
    author: author(catalog),
    homepage: entry.homepage,
    repository: catalog.repository,
    license: catalog.license,
    keywords: entry.tags,
    category: entry.category,
  };
}

export function renderGrokPluginManifest(catalog, entry) {
  const manifest = {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
    author: author(catalog),
    homepage: entry.homepage,
    repository: catalog.repository,
    license: catalog.license,
    keywords: entry.tags,
  };
  if (hasMcp(entry)) manifest.mcpServers = "./mcp.json";
  return manifest;
}

export function renderKimiPluginManifest(catalog, entry) {
  const manifest = {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
    keywords: entry.tags,
    homepage: entry.homepage,
    license: catalog.license,
    author: { name: catalog.owner.name },
    skills: "./skills",
  };
  if (hasMcp(entry))
    manifest.mcpServers = JSON.parse(
      readFileSync(join(ROOT, entry.directory, "mcp.json"), "utf8"),
    ).mcpServers;
  manifest.interface = {
    displayName: entry.display_name,
    shortDescription: entry.description,
  };
  return manifest;
}

export function renderAntigravityPluginManifest(catalog, entry) {
  const manifest = {
    $schema: "https://antigravity.google/schemas/v1/plugin.json",
    name: entry.id,
    displayName: entry.display_name,
    version: catalog.releaseVersion,
    description: entry.description,
    author: author(catalog),
    homepage: entry.homepage,
    repository: catalog.repository,
    license: catalog.license,
    keywords: entry.tags,
  };
  if (hasMcp(entry)) manifest.mcpServers = "./mcp.json";
  return manifest;
}

export function renderOmpPluginManifest(catalog, entry) {
  const manifest = {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
    author: author(catalog),
    homepage: entry.homepage,
    repository: catalog.repository,
    license: catalog.license,
    keywords: entry.tags,
  };
  if (hasMcp(entry)) manifest.mcpServers = "./mcp.json";
  return manifest;
}

export function renderDevinPluginManifest(catalog, entry) {
  const manifest = {
    name: entry.id,
    version: catalog.releaseVersion,
    description: entry.description,
  };
  if (hasMcp(entry)) manifest.mcpServers = "mcp.json";
  return manifest;
}

export function renderDevinRootManifest(catalog) {
  return {
    name: catalog.marketplace_name,
    version: catalog.releaseVersion,
    description: "DStack skill plugins for agentic engineering workflows.",
    skills: [],
    requiredPlugins: catalog.entries.map((entry) => `./${entry.directory}`),
  };
}

export function renderHermesPluginManifest(catalog, entry) {
  const q = (value) => JSON.stringify(value);
  return [
    `name: ${q(entry.id)}`,
    `version: ${q(catalog.releaseVersion)}`,
    `description: ${q(entry.description)}`,
    `author: ${q(catalog.owner.name)}`,
    "manifest_version: 2",
    `license: ${q(catalog.license)}`,
    `homepage: ${q(entry.homepage)}`,
    `tags: [${entry.tags.map(q).join(", ")}]`,
    "",
  ].join("\n");
}

export const HERMES_PLUGIN_ENTRY = `from pathlib import Path
from typing import Any


def _scalar(raw):
    value = raw.strip()
    if value.startswith("'"):
        result = []
        i = 1
        while i < len(value):
            ch = value[i]
            if ch == "'":
                if i + 1 < len(value) and value[i + 1] == "'":
                    result.append("'")
                    i += 2
                    continue
                if i != len(value) - 1:
                    raise ValueError("trailing content after single-quoted scalar")
                return "".join(result)
            result.append(ch)
            i += 1
        raise ValueError("unterminated single-quoted scalar")
    if value.startswith('"'):
        result = []
        i = 1
        escapes = {
            '"': '"',
            "\\\\": "\\\\",
            "/": "/",
            "b": "\\b",
            "f": "\\f",
            "n": "\\n",
            "r": "\\r",
            "t": "\\t",
        }
        while i < len(value):
            ch = value[i]
            if ch == '"':
                if i != len(value) - 1:
                    raise ValueError("trailing content after double-quoted scalar")
                return "".join(result)
            if ch == "\\\\":
                if i + 1 >= len(value):
                    raise ValueError("unterminated double-quoted scalar")
                esc = value[i + 1]
                if esc == "u":
                    hex_digits = value[i + 2 : i + 6]
                    if len(hex_digits) != 4 or any(
                        c not in "0123456789abcdefABCDEF" for c in hex_digits
                    ):
                        raise ValueError(
                            "invalid unicode escape in double-quoted scalar"
                        )
                    code = int(hex_digits, 16)
                    if 0xD800 <= code <= 0xDFFF:
                        raise ValueError(
                            "surrogate unicode escape in double-quoted scalar"
                        )
                    result.append(chr(code))
                    i += 6
                    continue
                if esc not in escapes:
                    raise ValueError("invalid escape in double-quoted scalar")
                result.append(escapes[esc])
                i += 2
                continue
            if ord(ch) < 0x20:
                raise ValueError(
                    "unescaped control character in double-quoted scalar"
                )
            result.append(ch)
            i += 1
        raise ValueError("unterminated double-quoted scalar")
    return value


def _description(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    text = text.replace("\\r\\n", "\\n").replace("\\r", "\\n")
    lines = text.split("\\n")
    if not lines or lines[0] != "---":
        return ""
    for line in lines[1:]:
        if line.rstrip(" \\t") == "---":
            break
        key, separator, raw = line.partition(":")
        if separator and key == "description":
            return _scalar(raw)
    return ""


def register(ctx: Any) -> None:
    skills = Path(__file__).parent / "skills"
    for child in sorted(skills.iterdir()):
        skill_md = child / "SKILL.md"
        if child.is_dir() and skill_md.is_file():
            try:
                description = _description(skill_md)
            except Exception:
                continue
            ctx.register_skill(child.name, skill_md, description)
`;

export function renderClaudeMarketplace(catalog) {
  return {
    $schema: CLAUDE_MARKETPLACE_SCHEMA,
    name: catalog.marketplace_name,
    owner: catalog.owner,
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      source: `./${entry.directory}`,
      description: entry.description,
      version: catalog.releaseVersion,
      author: author(catalog),
      homepage: entry.homepage,
      license: catalog.license,
      keywords: entry.tags,
      category: entry.category,
      policy: { installation: "AVAILABLE", authentication: "ON_USE" },
    })),
  };
}

export function renderCodexMarketplace(catalog) {
  return {
    name: catalog.marketplace_name,
    interface: { displayName: "DStack" },
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      source: { source: "local", path: `./${entry.directory}` },
      policy: { installation: "AVAILABLE", authentication: "ON_USE" },
      category: entry.category,
    })),
  };
}

export function renderCursorMarketplace(catalog) {
  return {
    name: catalog.marketplace_name,
    owner: catalog.owner,
    metadata: {
      description: "DStack skill plugins for agent harnesses.",
      version: catalog.releaseVersion,
    },
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      source: `./${entry.directory}`,
      description: entry.description,
      version: catalog.releaseVersion,
      author: author(catalog),
      homepage: entry.homepage,
      license: catalog.license,
      keywords: entry.tags,
      category: entry.category,
    })),
  };
}

export function renderGrokMarketplace(catalog) {
  return {
    name: catalog.marketplace_name,
    description: "DStack skill plugins for agent harnesses.",
    owner: { name: catalog.owner.name },
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      description: entry.description,
      category: entry.category,
      version: catalog.releaseVersion,
      homepage: entry.homepage,
      keywords: entry.tags,
      source: { type: "local", path: `./${entry.directory}` },
    })),
  };
}

export function renderKimiMarketplace(catalog) {
  return {
    version: "2",
    plugins: catalog.entries.map((entry) => ({
      id: entry.id,
      displayName: entry.display_name,
      description: entry.description,
      version: catalog.releaseVersion,
      homepage: entry.homepage,
      source: `../${entry.directory}`,
    })),
  };
}

export function renderAntigravityMarketplace(catalog) {
  return {
    name: catalog.marketplace_name,
    description: "DStack skill plugins for agent harnesses.",
    owner: catalog.owner,
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      source: `./${entry.directory}`,
      description: entry.description,
      version: catalog.releaseVersion,
      author: author(catalog),
      homepage: entry.homepage,
      license: catalog.license,
      keywords: entry.tags,
      category: entry.category,
    })),
  };
}

export function renderOmpMarketplace(catalog) {
  return {
    name: catalog.marketplace_name,
    owner: catalog.owner,
    metadata: {
      description: "DStack skill plugins for agent harnesses.",
      version: catalog.releaseVersion,
    },
    plugins: catalog.entries.map((entry) => ({
      name: entry.id,
      source: `./${entry.directory}`,
      description: entry.description,
      version: catalog.releaseVersion,
      author: author(catalog),
      homepage: entry.homepage,
      license: catalog.license,
      keywords: entry.tags,
      category: entry.category,
    })),
  };
}

export function parseScalar(raw) {
  const s = raw.trim();
  if (s.startsWith("'")) {
    let result = "";
    let i = 1;
    while (i < s.length) {
      const ch = s[i];
      if (ch === "'") {
        if (s[i + 1] === "'") {
          result += "'";
          i += 2;
          continue;
        }
        if (i !== s.length - 1) {
          throw new Error(
            `trailing content after single-quoted scalar: ${JSON.stringify(s)}`,
          );
        }
        return result;
      }
      result += ch;
      i += 1;
    }
    throw new Error(
      `unterminated single-quoted scalar: ${JSON.stringify(s)}`,
    );
  }
  if (s.startsWith('"')) {
    let result = "";
    let i = 1;
    while (i < s.length) {
      const ch = s[i];
      if (ch === '"') {
        if (i !== s.length - 1) {
          throw new Error(
            `trailing content after double-quoted scalar: ${JSON.stringify(s)}`,
          );
        }
        return result;
      }
      if (ch === "\\") {
        if (i + 1 >= s.length) {
          throw new Error(
            `unterminated double-quoted scalar: ${JSON.stringify(s)}`,
          );
        }
        const esc = s[i + 1];
        if (esc === "u") {
          const hex = s.slice(i + 2, i + 6);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) {
            throw new Error(
              `invalid \\u escape in double-quoted scalar: ${JSON.stringify(s)}`,
            );
          }
          const code = Number.parseInt(hex, 16);
          if (code >= 0xd800 && code <= 0xdfff) {
            throw new Error(
              `surrogate code point in \\u escape in double-quoted scalar: ${JSON.stringify(s)}`,
            );
          }
          result += String.fromCharCode(code);
          i += 6;
          continue;
        }
        const escapes = {
          '"': '"',
          "\\": "\\",
          "/": "/",
          b: "\b",
          f: "\f",
          n: "\n",
          r: "\r",
          t: "\t",
        };
        if (!Object.hasOwn(escapes, esc)) {
          throw new Error(
            `unsupported escape "\\${esc}" in double-quoted scalar: ${JSON.stringify(s)}`,
          );
        }
        result += escapes[esc];
        i += 2;
        continue;
      }
      const code = ch.charCodeAt(0);
      if (code < 0x20) {
        throw new Error(
          `unescaped control character U+${code.toString(16).toUpperCase().padStart(4, "0")} in double-quoted scalar: ${JSON.stringify(s)}`,
        );
      }
      result += ch;
      i += 1;
    }
    throw new Error(
      `unterminated double-quoted scalar: ${JSON.stringify(s)}`,
    );
  }
  return s;
}

export function parseFrontmatterRaw(text) {
  function* lines() {
    let pos = 0;
    for (const m of text.matchAll(/\r\n|\r|\n/g)) {
      yield text.slice(pos, m.index);
      pos = m.index + m[0].length;
    }
    if (pos < text.length) {
      yield text.slice(pos);
    }
  }
  const iterator = lines();
  const first = iterator.next();
  if (first.done || first.value !== "---") return null;
  const out = {};
  for (const line of iterator) {
    if (/^---[ \t]*$/.test(line)) return out;
    if (!line.trim()) continue;
    if (line.startsWith("---")) return null;
    if (/^\s/.test(line)) return null;
    const m = /^([A-Za-z0-9_-]+):[ \t]([\s\S]*)$/.exec(line);
    if (!m) return null;
    if (!m[2].trim()) return null;
    if (Object.hasOwn(out, m[1])) return null;
    out[m[1]] = m[2].replace(/^[ \t]+|[ \t]+$/g, "");
  }
  return null;
}

const EXPLICIT_BOOLEANS = new Map([
  ["true", true],
  ["True", true],
  ["TRUE", true],
  ["false", false],
  ["False", false],
  ["FALSE", false],
]);

export function parseExplicitBoolean(raw) {
  if (raw === undefined) return undefined;
  if (typeof raw === "string") {
    const trimmed = raw.replace(/^[ \t]+|[ \t]+$/g, "");
    if (EXPLICIT_BOOLEANS.has(trimmed)) {
      return EXPLICIT_BOOLEANS.get(trimmed);
    }
  }
  throw new Error(
    `invalid boolean ${JSON.stringify(raw)}: expected unquoted true, True, TRUE, false, False, or FALSE`,
  );
}

export function parseFrontmatter(text) {
  const raw = parseFrontmatterRaw(text);
  if (raw === null) return null;
  const out = {};
  for (const [key, value] of Object.entries(raw)) {
    try {
      out[key] = parseScalar(value);
    } catch {
      return null;
    }
  }
  return out;
}

export function firstSentence(desc) {
  const m = /(.+?\.)\s/.exec(desc);
  return m ? m[1] : desc;
}

export function tableCell(text) {
  return text.replace(/\\/g, "\\\\").replace(/\|/g, "\\|").replace(/\s*\n\s*/g, " ").trim();
}

export function skillTrigger(entry, slug) {
  const path = join(ROOT, entry.directory, "skills", slug, "SKILL.md");
  const front = parseFrontmatter(readFileSync(path, "utf8"));
  if (front === null) throw new Error(`${slug}: invalid frontmatter in ${path}`);
  return firstSentence(front.description ?? "").trim();
}

export function skillRows(entry, root = ROOT) {
  const dir = join(root, entry.directory, "skills");
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();
}

const repoSlug = (catalog) =>
  catalog.repository.replace(/^https:\/\/github\.com\//, "");

// Verified against hermes-agent 6337f1f2 on 2026-10-30 (see docs/specs/distribution-surfaces.md):
// tools/plugin_guard.py marks dstack-native dangerous on security teaching examples, and --force
// does not override a dangerous verdict.
export const HERMES_UNAVAILABLE_PLUGINS = new Set(["dstack-native"]);
export const HERMES_VERIFIED_REF = "6337f1f2";
export const HERMES_VERIFIED_DATE = "2026-10-30";

export function renderPluginReadme(catalog, entry, skills) {
  const hermesUnavailable = HERMES_UNAVAILABLE_PLUGINS.has(entry.id);
  const installLines = [
    "```bash",
    `# Claude Code`,
    `/plugin marketplace add gosuda/The-Dalcom-Skills`,
    `/plugin install ${entry.id}@${catalog.marketplace_name}`,
    "",
    `# Codex`,
    `codex plugin marketplace add gosuda/The-Dalcom-Skills`,
    `codex plugin add ${entry.id}@${catalog.marketplace_name}`,
    "",
    `# omp`,
    `omp plugin marketplace add gosuda/The-Dalcom-Skills`,
    `omp plugin install ${entry.id}@${catalog.marketplace_name}`,
    "",
    `# Devin`,
    `devin plugins install ${repoSlug(catalog)}#${entry.directory} --yes`,
    "",
    ...(hermesUnavailable
      ? []
      : [
          `# Hermes Agent`,
          `hermes plugins install ${repoSlug(catalog)}/${entry.directory} --enable`,
          "",
        ]),
    `# Antigravity`,
    `agy plugin install https://github.com/${repoSlug(catalog)}`,
    `agy plugin install ${entry.id}@${catalog.marketplace_name}`,
    "```",
  ];
  if (hermesUnavailable) {
    installLines.push(
      "",
      `Hermes Agent cannot install \`${entry.id}\` as a whole plugin (\`hermes-agent\` \`${HERMES_VERIFIED_REF}\`, verified ${HERMES_VERIFIED_DATE}): its install-time scanner marks security teaching examples as dangerous and \`--force\` does not override the verdict. Use another supported surface above or \`gh skill install\` below instead.`,
    );
  }
  const sameTreeAgents = hermesUnavailable
    ? "Cursor, Grok, Kimi, Devin, and Antigravity"
    : "Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity";
  const invokeForms = [
    `\`/${entry.id}:<name>\` in Claude Code or Devin`,
    `\`$<name>\` in Codex`,
    `\`/skill:<name>\` in omp`,
    ...(hermesUnavailable ? [] : [`\`${entry.id}:<name>\` in Hermes Agent`]),
  ].join(", ");
  const lines = [
    `# ${entry.display_name}`,
    "",
    entry.description,
    "",
    `${skills.length} skill${skills.length === 1 ? "" : "s"}, category ${entry.category}. Install the whole plugin below, or take a single skill with \`gh skill install\`.`,
    "",
    "## Install",
    "",
    ...installLines,
    "",
    "### Individual (gh skill)",
    "",
    "```shell",
    `gh skill install ${repoSlug(catalog)} ${entry.directory}/skills/<skill> \\`,
    "  --agent <agent> --scope user",
    "```",
    "",
    "`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.",
    "",
    `${sameTreeAgents} install from this same tree. The repository README gives each command.`,
    "",
    "## Skills",
    "",
    `Each row states when to reach for the skill. Invoke one as ${invokeForms}, or type \`/\` and pick it in Cursor.`,
    "",
    "| Skill | Trigger |",
    "|---|---|",
    ...skills.map(
      (slug) => `| ${slug} | ${tableCell(skillTrigger(entry, slug))} |`,
    ),
    "",
    "## Workflows",
    "",
    "[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.",
    "",
  ];
  return lines.join("\n");
}

const ROOT_README_TABLE = /(^## Plugins\n\n)(?:\|[^\n]*\n)+/m;

export function renderRootReadme(catalog, current) {
  const entries = catalog.entries;
  const half = Math.ceil(entries.length / 2);
  const rows = [];
  for (let i = 0; i < half; i += 1) {
    const left = entries[i];
    const right = entries[i + half];
    const cells = [left.id, left.category];
    if (right) cells.push(right.id, right.category);
    else cells.push("", "");
    rows.push(`| ${cells.join(" | ")} |`);
  }
  const table = [
    "| Plugin | Category | Plugin | Category |",
    "|---|---|---|---|",
    ...rows,
    "",
  ].join("\n");
  if (!ROOT_README_TABLE.test(current))
    throw new Error("README.md: no plugin table found under a '## Plugins' heading");
  let out = current.replace(ROOT_README_TABLE, `$1${table}`);
  const counts = entries.map((entry) => [entry.id, skillRows(entry).length]);
  const total = counts.reduce((n, [, c]) => n + c, 0);
  const plugins = counts.length;
  if (!/^\d+ skills in \d+ plugins\./m.test(out))
    throw new Error("README.md: no skills-in-plugins sentence found");
  out = out.replace(
    /^\d+ skills in \d+ plugins\./m,
    `${total} skills in ${plugins} plugins.`,
  );
  const top = [...counts].sort((a, b) => b[1] - a[1]).slice(0, 3);
  if (!/^The largest plugins are [^\n]*\n/m.test(out))
    throw new Error("README.md: no largest-plugins sentence found");
  out = out.replace(
    /^The largest plugins are [^\n]*\n/m,
    `The largest plugins are ${top.map(([id, c]) => `\`${id}\` at ${c}`).join(", ").replace(/, ([^,]*)$/, ", and $1")}.\n`,
  );
  return out;
}

export function surfacePlan(catalog) {
  const files = new Map();
  files.set(".claude-plugin/marketplace.json", renderClaudeMarketplace(catalog));
  files.set(".codex-plugin/marketplace.json", renderCodexMarketplace(catalog));
  files.set(".cursor-plugin/marketplace.json", renderCursorMarketplace(catalog));
  files.set(".grok-plugin/marketplace.json", renderGrokMarketplace(catalog));
  files.set(".kimi-plugin/marketplace.json", renderKimiMarketplace(catalog));
  files.set(".antigravity-plugin/marketplace.json", renderAntigravityMarketplace(catalog));
  files.set(".omp-plugin/marketplace.json", renderOmpMarketplace(catalog));
  files.set(".devin-plugin/plugin.json", renderDevinRootManifest(catalog));
  for (const entry of catalog.entries) {
    files.set(
      `${entry.directory}/.claude-plugin/plugin.json`,
      renderClaudePluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.codex-plugin/plugin.json`,
      renderCodexPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.cursor-plugin/plugin.json`,
      renderCursorPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.grok-plugin/plugin.json`,
      renderGrokPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.kimi-plugin/plugin.json`,
      renderKimiPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.antigravity-plugin/plugin.json`,
      renderAntigravityPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.omp-plugin/plugin.json`,
      renderOmpPluginManifest(catalog, entry),
    );
    files.set(
      `${entry.directory}/.devin-plugin/plugin.json`,
      renderDevinPluginManifest(catalog, entry),
    );
  }
  return files;
}
