import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  cpSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { ROOT } from "../plugin-surfaces.mjs";

const COPY_ITEMS = [
  "catalog",
  "plugins",
  "scripts",
  "licenses",
  "LICENSE",
  "README.md",
  "CONTRIBUTING.md",
  ".claude-plugin",
  ".codex-plugin",
  ".cursor-plugin",
  ".grok-plugin",
  ".kimi-plugin",
  ".antigravity-plugin",
  ".omp-plugin",
  ".devin-plugin",
];

function makeWorkspaceCopy() {
  const dir = mkdtempSync(join(tmpdir(), "dalcom-guide-nesting-"));
  for (const item of COPY_ITEMS) {
    cpSync(join(ROOT, item), join(dir, item), { recursive: true });
  }
  return dir;
}

function runScript(root, script) {
  return spawnSync(process.execPath, [join(root, "scripts", script)], {
    cwd: root,
    encoding: "utf8",
  });
}

function withWorkspace(fn) {
  const dir = makeWorkspaceCopy();
  try {
    return fn(dir);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

test("removing the only guide mention of a skill fails with exact skill and location", () => {
  withWorkspace((dir) => {
    const refPath = "plugins/dstack-core/skills/dstack-guide/references/dstack-marketing.md";
    const full = join(dir, refPath);
    const original = readFileSync(full, "utf8");
    const updated = original.replace("`/skill:developer-search`, ", "");
    assert.notEqual(updated, original, "expected developer-search mention to exist");
    writeFileSync(full, updated);

    const res = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(res.status, 0);
    assert.match(res.stderr, /missing guide coverage:/);
    assert.match(
      res.stderr,
      /plugins\/dstack-marketing\/skills\/developer-search\/SKILL\.md: missing guide route for \/skill:developer-search/,
    );
  });
});

test("unknown guide slug fails with exact skill and line number while placeholders pass", () => {
  withWorkspace((dir) => {
    const refPath = "plugins/dstack-core/skills/dstack-guide/references/dstack-marketing.md";
    const full = join(dir, refPath);
    const original = readFileSync(full, "utf8");
    const lines = original.split(/\r?\n/);
    const lineNum = lines.length + 1;
    writeFileSync(full, `${original}\n- Extra: \`/skill:no-such-skill\` and \`/skill:<slug>\` and \`/skill:practice-*\`.\n`);

    const res = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(res.status, 0);
    assert.match(
      res.stderr,
      new RegExp(`${refPath.replace(/[./]/g, "\\$&")}:${lineNum}: /skill:no-such-skill names no skill`),
    );
    assert.doesNotMatch(res.stderr, /<slug>/);
    assert.doesNotMatch(res.stderr, /practice-\*/);
  });
});

test("removing or adding a spurious (user only) marker fails with exact skill and location", () => {
  withWorkspace((dir) => {
    const refPath = "plugins/dstack-core/skills/dstack-guide/references/dstack-marketing.md";
    const full = join(dir, refPath);
    const original = readFileSync(full, "utf8");
    const lineNum = original.split(/\r?\n/).findIndex((l) => l.includes("`/skill:developer-social-drafts`")) + 1;
    assert.ok(lineNum > 0);

    // Missing (user only) on a user-only skill.
    writeFileSync(
      full,
      original.replace(
        "`/skill:developer-social-drafts` (user only, refuses personal founder narratives)",
        "`/skill:developer-social-drafts` (refuses personal founder narratives)",
      ),
    );
    const missingRes = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(missingRes.status, 0);
    assert.match(
      missingRes.stderr,
      new RegExp(
        `${refPath.replace(/[./]/g, "\\$&")}:${lineNum}: /skill:developer-social-drafts is user-only but missing \\(user only\\) marker`,
      ),
    );

    // Spurious (user only) on a model-invocable skill.
    const ordinaryLineNum = original.split(/\r?\n/).findIndex((l) => l.includes("`/skill:developer-video`")) + 1;
    writeFileSync(
      full,
      original.replace("`/skill:developer-video`", "`/skill:developer-video` (user only)"),
    );
    const spuriousRes = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(spuriousRes.status, 0);
    assert.match(
      spuriousRes.stderr,
      new RegExp(
        `${refPath.replace(/[./]/g, "\\$&")}:${ordinaryLineNum}: /skill:developer-video has spurious \\(user only\\) marker`,
      ),
    );
  });
});

test("adjacent ordinary and user-only commands on one line are checked independently", () => {
  withWorkspace((dir) => {
    const refPath = "plugins/dstack-core/skills/dstack-guide/references/dstack-marketing.md";
    const full = join(dir, refPath);
    const original = readFileSync(full, "utf8");
    const lineNum = original.split(/\r?\n/).length + 1;
    const escapedPath = refPath.replace(/[./]/g, "\\$&");

    // Both correct.
    writeFileSync(
      full,
      `${original}\n- Adjacent: \`/skill:developer-video\` \`/skill:developer-publishing\` (user only)\n`,
    );
    const okRes = runScript(dir, "check-skill-routes.mjs");
    assert.equal(okRes.status, 0, okRes.stderr);

    // Ordinary marked, user-only unmarked -> both flagged independently.
    writeFileSync(
      full,
      `${original}\n- Adjacent: \`/skill:developer-video\` (user only) \`/skill:developer-publishing\`\n`,
    );
    const bothBad = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(bothBad.status, 0);
    assert.match(
      bothBad.stderr,
      new RegExp(`${escapedPath}:${lineNum}: /skill:developer-video has spurious \\(user only\\) marker`),
    );
    assert.match(
      bothBad.stderr,
      new RegExp(`${escapedPath}:${lineNum}: /skill:developer-publishing is user-only but missing \\(user only\\) marker`),
    );

    // Only user-only unmarked.
    writeFileSync(
      full,
      `${original}\n- Adjacent: \`/skill:developer-video\` \`/skill:developer-publishing\`\n`,
    );
    const onlyUserBad = runScript(dir, "check-skill-routes.mjs");
    assert.notEqual(onlyUserBad.status, 0);
    assert.doesNotMatch(onlyUserBad.stderr, /developer-video/);
    assert.match(
      onlyUserBad.stderr,
      new RegExp(`${escapedPath}:${lineNum}: /skill:developer-publishing is user-only but missing \\(user only\\) marker`),
    );
  });
});

test("nested reference dir without SKILL.md passes; deeply nested SKILL.md and duplicate owner fail", () => {
  withWorkspace((dir) => {
    const nestedRefDir = join(dir, "plugins/dstack-core/skills/askme/references/nested");
    mkdirSync(nestedRefDir, { recursive: true });
    writeFileSync(join(nestedRefDir, "notes.md"), "# Nested notes\n");

    const okRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.equal(okRes.status, 0, okRes.stderr);

    const probeDir = join(dir, "plugins/dstack-core/skills/askme/references/probe");
    mkdirSync(probeDir, { recursive: true });
    writeFileSync(
      join(probeDir, "SKILL.md"),
      "---\nname: probe\ndescription: 'Use when testing nesting.'\n---\n\n# Probe\n",
    );

    const nestedRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(nestedRes.status, 0);
    assert.match(nestedRes.stderr, /dstack-core\/askme: nested SKILL\.md at references\/probe\/ never loads/);

    rmSync(probeDir, { recursive: true, force: true });

    // Second owner: copy askme skill directory into a second plugin.
    cpSync(
      join(dir, "plugins/dstack-core/skills/askme"),
      join(dir, "plugins/dstack-git/skills/askme"),
      { recursive: true },
    );
    const dupeRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(dupeRes.status, 0);
    assert.match(dupeRes.stderr, /duplicate skill owner: askme owned by dstack-core, dstack-git/);
  });
});
