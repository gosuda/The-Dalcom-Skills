#!/usr/bin/env node
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { ROOT, loadCatalog, skillRows, parseFrontmatter, parseFrontmatterRaw, firstSentence } from "./plugin-surfaces.mjs";

const NAME_LITERALS = {
  "agents-md": "AGENTS.md",
  "atomic-issues-prs": "Atomic Issues and PRs",
};

const ACRONYMS = {
  api: "API",
  ci: "CI",
  gh: "GH",
  gdb: "GDB",
  pr: "PR",
  tui: "TUI",
  cli: "CLI",
  ui: "UI",
  css: "CSS",
  html: "HTML",
  sql: "SQL",
  aws: "AWS",
  gcp: "GCP",
  id: "ID",
  ai: "AI",
  llm: "LLM",
  mcp: "MCP",
  yaml: "YAML",
  json: "JSON",
  url: "URL",
  http: "HTTP",
  jwt: "JWT",
  oauth: "OAuth",
  ux: "UX",
  seo: "SEO",
  adr: "ADR",
  md: "MD",
  npm: "NPM",
  pdf: "PDF",
  qa: "QA",
  e2e: "E2E",
  sdk: "SDK",
};

function titleCaseName(name) {
  if (NAME_LITERALS[name]) return NAME_LITERALS[name];
  return name
    .split("-")
    .map((tok) => {
      const key = tok.toLowerCase();
      if (ACRONYMS[key]) return ACRONYMS[key];
      return tok.charAt(0).toUpperCase() + tok.slice(1).toLowerCase();
    })
    .join(" ");
}

const SHORT_DESC_MAX = 1024;
function shortDescriptionFrom(desc) {
  const sentence = firstSentence(desc);
  if (sentence.length <= SHORT_DESC_MAX) return sentence;
  const cut = sentence.slice(0, SHORT_DESC_MAX);
  const boundary = Math.max(
    cut.lastIndexOf(", "),
    cut.lastIndexOf("; "),
    cut.lastIndexOf(": "),
    cut.lastIndexOf(" \u2014 "),
    cut.lastIndexOf(" "),
  );
  return (boundary > 0 ? cut.slice(0, boundary) : cut).replace(/[\s,;:\u2014\u2013-]+$/u, "");
}

function renderManifest(slug) {
  const dir = skillDirs.get(slug);
  if (!dir) throw new Error(`${slug}: not in any plugin skills/ directory`);
  const skillPath = join(ROOT, dir, "SKILL.md");
  if (!existsSync(skillPath)) throw new Error(`${slug}: missing SKILL.md`);
  const content = readFileSync(skillPath, "utf8");
  const raw = parseFrontmatterRaw(content);
  const fm = parseFrontmatter(content);
  if (!raw || !fm) throw new Error(`${slug}: missing/invalid frontmatter`);
  if (!fm.name) throw new Error(`${slug}: frontmatter has no name`);
  const invocation = raw["disable-model-invocation"];
  if (invocation !== undefined && invocation !== "true" && invocation !== "false") {
    throw new Error(
      `${slug}: disable-model-invocation must be a boolean (true or false), got ${JSON.stringify(invocation)}`,
    );
  }
  const allowImplicitInvocation = invocation !== "true";
  const display_name = titleCaseName(fm.name);
  const short_description = shortDescriptionFrom(fm.description);
  const yaml =
    `interface:\n` +
    `  display_name: ${JSON.stringify(display_name)}\n` +
    `  short_description: ${JSON.stringify(short_description)}\n` +
    `policy:\n` +
    `  allow_implicit_invocation: ${allowImplicitInvocation}\n`;
  return { slug, dir, display_name, short_description, yaml };
}

function selfTest() {
  const root = mkdtempSync(join(tmpdir(), "dstack-manifests-"));
  try {
    const script = "scripts/render-skill-manifests.mjs";
    mkdirSync(join(root, "scripts"));
    for (const file of [script, "scripts/plugin-surfaces.mjs"])
      copyFileSync(join(ROOT, file), join(root, file));
    const directory = "plugins/dstack-fixture";
    mkdirSync(join(root, "catalog"));
    writeFileSync(join(root, "catalog/plugins.json"), JSON.stringify({
      schema: "odin-plugin-catalog/v1",
      entries: [{ index: 1, id: "dstack-fixture", directory }],
    }));
    const cases = [
      ["human-choice", "disable-model-invocation: true\n", "false"],
      ["model-choice", "disable-model-invocation: false\n", "true"],
      ["default-choice", "", "true"],
      ["user-only-body-example", "disable-model-invocation: true\n", "false", "\ndisable-model-invocation: false\n"],
    ];
    const paths = cases.map(([slug, setting, , body = ""]) => {
      const dir = join(root, directory, "skills", slug);
      mkdirSync(dir, { recursive: true });
      writeFileSync(join(dir, "SKILL.md"), `---\nname: ${slug}\ndescription: Use this fixture to check invocation policy.\n${setting}---\n${body}`);
      return join(dir, "agents", "openai.yaml");
    });
    const run = spawnSync(process.execPath, [script, "--only", cases.map(([slug]) => slug).join(",")], {
      cwd: root, encoding: "utf8", timeout: 3000,
    });
    if (run.error) throw run.error;
    assert.equal(run.status, 0, run.stderr);
    for (const [i, [slug, , expected]] of cases.entries()) {
      const manifest = readFileSync(paths[i], "utf8");
      const fields = [...manifest.matchAll(/^policy:\n(?:  [^\n]+\n)*?  allow_implicit_invocation: (true|false)$/gm)];
      assert.deepEqual(fields.map((field) => field[1]), [expected], `${slug}: wrong or missing invocation policy`);
    }
    const invalidCases = [
      ["invalid-yes-choice", "disable-model-invocation: yes\n"],
      ["invalid-quoted-choice", 'disable-model-invocation: "true"\n'],
      ['invalid-trailing-choice', 'disable-model-invocation: true later\n'],
      ["invalid-body-example-choice", "disable-model-invocation: false\n--- # end\n\n"],
    ];
    for (const [slug, setting] of invalidCases) {
      const dir = join(root, directory, "skills", slug);
      mkdirSync(dir, { recursive: true });
      writeFileSync(join(dir, "SKILL.md"), `---\nname: ${slug}\ndescription: Use this fixture to check invocation policy.\n${setting}---\n`);
      const runInvalid = spawnSync(process.execPath, [script, "--only", slug], {
        cwd: root, encoding: "utf8", timeout: 3000,
      });
      if (runInvalid.error) throw runInvalid.error;
      assert.equal(runInvalid.status, 1, `${slug}: expected exit 1, got ${runInvalid.status}: ${runInvalid.stderr}`);
      assert.match(runInvalid.stderr, /disable-model-invocation[^\n]*boolean|missing\/invalid frontmatter/);
      assert.equal(existsSync(join(dir, "agents", "openai.yaml")), false, `${slug}: invalid fixture must not write a manifest`);
    }
    process.stdout.write("Manifest policy: explicit disable, explicit enable, and default verified.\n");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

const args = process.argv.slice(2);
if (args.includes("--self-test")) { selfTest(); process.exit(0); }
const skillDirs = new Map(
  loadCatalog().entries.flatMap((entry) =>
    skillRows(entry).map((slug) => [slug, `${entry.directory}/skills/${slug}`]),
  ),
);
const check = args.includes("--check");
const onlyIdx = args.indexOf("--only");
let targets = null;
if (onlyIdx !== -1) {
  const val = args[onlyIdx + 1];
  if (!val) {
    console.error("render-skill-manifests: --only requires a slug list");
    process.exit(2);
  }
  targets = val.split(",").map((s) => s.trim()).filter(Boolean);
} else {
  targets = [...skillDirs.keys()].sort();
}

const errors = [];
const drifted = [];
let written = 0;

for (const slug of targets) {
  let manifest;
  try {
    manifest = renderManifest(slug);
  } catch (e) {
    errors.push(e.message);
    continue;
  }
  if (manifest.short_description.length < 25) {
    errors.push(
      `${slug}: short_description under 25 chars (${manifest.short_description.length}): "${manifest.short_description}"`,
    );
  }
  const dest = join(ROOT, manifest.dir, "agents", "openai.yaml");
  if (check) {
    if (!existsSync(dest)) {
      drifted.push(`${dest.slice(ROOT.length + 1)} (missing)`);
    } else {
      const onDisk = readFileSync(dest, "utf8");
      if (onDisk !== manifest.yaml) drifted.push(dest.slice(ROOT.length + 1));
    }
  } else {
    mkdirSync(dirname(dest), { recursive: true });
    writeFileSync(dest, manifest.yaml);
    process.stdout.write(`${manifest.dir}/agents/openai.yaml\n`);
    written += 1;
  }
}

if (errors.length) {
  for (const e of errors) console.error(`render-skill-manifests: ${e}`);
  console.error(`render-skill-manifests: ${errors.length} error(s)`);
}
if (check && drifted.length) {
  for (const p of drifted) console.error(`render-skill-manifests: drift ${p}`);
  console.error(`render-skill-manifests: ${drifted.length} drifted manifest(s)`);
}
if (errors.length || (check && drifted.length)) process.exit(1);
if (!check) process.stdout.write(`wrote ${written} manifest(s)\n`);
else process.stdout.write(`manifests match (${targets.length})\n`);
