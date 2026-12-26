import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  cpSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import { test } from "node:test";
import { ROOT, loadCatalog } from "../plugin-surfaces.mjs";

const COPY_ITEMS = [
  "catalog",
  "plugins",
  "scripts",
  "licenses",
  "LICENSE",
  "README.md",
  "CONTRIBUTING.md",
  "install.sh",
  "install.ps1",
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
  const dir = mkdtempSync(join(tmpdir(), "dalcom-release-version-"));
  for (const item of COPY_ITEMS) {
    cpSync(join(ROOT, item), join(dir, item), { recursive: true });
  }
  return dir;
}

function snapshotTree(root, current = root, out = new Map()) {
  for (const entry of readdirSync(current, { withFileTypes: true })) {
    const full = join(current, entry.name);
    if (entry.isDirectory()) {
      snapshotTree(root, full, out);
    } else {
      out.set(relative(root, full), readFileSync(full));
    }
  }
  return out;
}

function assertSnapshotsEqual(before, after, label) {
  const beforeKeys = [...before.keys()].sort();
  const afterKeys = [...after.keys()].sort();
  assert.deepEqual(afterKeys, beforeKeys, `${label}: file set changed`);
  for (const key of beforeKeys) {
    assert.ok(
      before.get(key).equals(after.get(key)),
      `${label}: file bytes changed for ${key}`,
    );
  }
}

function writeCatalogVersion(root, mutate) {
  const path = join(root, "catalog/plugins.json");
  const catalog = JSON.parse(readFileSync(path, "utf8"));
  mutate(catalog);
  writeFileSync(path, `${JSON.stringify(catalog, null, 2)}\n`);
  return catalog;
}

function runScript(root, script, args = []) {
  return spawnSync(process.execPath, [join(root, "scripts", script), ...args], {
    cwd: root,
    encoding: "utf8",
  });
}

const INVALID_CASES = [
  ["missing", (c) => delete c.releaseVersion, /missing required releaseVersion/],
  ["null", (c) => (c.releaseVersion = null), /missing required releaseVersion/],
  ["empty string", (c) => (c.releaseVersion = ""), /empty releaseVersion/],
  ["whitespace string", (c) => (c.releaseVersion = "   "), /empty releaseVersion/],
  ["number", (c) => (c.releaseVersion = 3.1), /expected a non-empty semver string/],
  ["boolean", (c) => (c.releaseVersion = true), /expected a non-empty semver string/],
  ["object", (c) => (c.releaseVersion = { major: 3 }), /expected a non-empty semver string/],
  ["array", (c) => (c.releaseVersion = ["3.1.5"]), /expected a non-empty semver string/],
  ["two-part version", (c) => (c.releaseVersion = "3.1"), /expected valid semver/],
  ["v-prefixed version", (c) => (c.releaseVersion = "v3.1.5"), /expected valid semver/],
  ["leading zero", (c) => (c.releaseVersion = "03.1.5"), /expected valid semver/],
  ["trailing space", (c) => (c.releaseVersion = "3.1.5 "), /expected valid semver/],
  ["non-semver text", (c) => (c.releaseVersion = "latest"), /expected valid semver/],
];

test("loadCatalog and render reject invalid releaseVersion before writing any file", () => {
  const dir = makeWorkspaceCopy();
  try {
    for (const [label, mutate, pattern] of INVALID_CASES) {
      writeCatalogVersion(dir, mutate);
      assert.throws(() => loadCatalog(dir), pattern, `loadCatalog: ${label}`);

      const before = snapshotTree(dir);
      const res = runScript(dir, "render-plugin-surfaces.mjs");
      const after = snapshotTree(dir);

      assert.notEqual(res.status, 0, `render exit status for ${label}`);
      assert.match(res.stderr, pattern, `render stderr for ${label}`);
      assertSnapshotsEqual(before, after, `render (${label})`);
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("patch bump updates versioned manifests while leaving schema and versionless entries unchanged", () => {
  const dir = makeWorkspaceCopy();
  try {
    const original = JSON.parse(readFileSync(join(dir, "catalog/plugins.json"), "utf8"));
    const oldVersion = original.releaseVersion;
    const [major, minor, patch] = oldVersion.split(".").map(Number);
    const nextVersion = `${major}.${minor}.${patch + 1}`;

    const catalog = writeCatalogVersion(dir, (c) => {
      c.releaseVersion = nextVersion;
    });

    const renderRes = runScript(dir, "render-plugin-surfaces.mjs");
    assert.equal(renderRes.status, 0, renderRes.stderr);

    const devinRoot = JSON.parse(
      readFileSync(join(dir, ".devin-plugin/plugin.json"), "utf8"),
    );
    assert.equal(devinRoot.version, nextVersion);

    const kimiRegistry = JSON.parse(
      readFileSync(join(dir, ".kimi-plugin/marketplace.json"), "utf8"),
    );
    assert.equal(kimiRegistry.version, "2");
    for (const plugin of kimiRegistry.plugins) {
      assert.equal(plugin.version, nextVersion);
    }

    const codexRegistry = JSON.parse(
      readFileSync(join(dir, ".codex-plugin/marketplace.json"), "utf8"),
    );
    assert.equal("metadata" in codexRegistry, false);
    for (const plugin of codexRegistry.plugins) {
      assert.equal("version" in plugin, false);
    }

    for (const registry of [
      ".cursor-plugin/marketplace.json",
      ".omp-plugin/marketplace.json",
    ]) {
      const parsed = JSON.parse(readFileSync(join(dir, registry), "utf8"));
      assert.equal(parsed.metadata.version, nextVersion);
      for (const plugin of parsed.plugins) {
        assert.equal(plugin.version, nextVersion);
      }
    }

    for (const entry of catalog.entries) {
      for (const dotdir of [
        ".claude-plugin",
        ".codex-plugin",
        ".cursor-plugin",
        ".grok-plugin",
        ".kimi-plugin",
        ".antigravity-plugin",
        ".omp-plugin",
        ".devin-plugin",
      ]) {
        const manifest = JSON.parse(
          readFileSync(join(dir, entry.directory, dotdir, "plugin.json"), "utf8"),
        );
        assert.equal(
          manifest.version,
          nextVersion,
          `${entry.id}/${dotdir}/plugin.json version`,
        );
      }
      const yaml = readFileSync(join(dir, entry.directory, "plugin.yaml"), "utf8");
      assert.match(yaml, new RegExp(`^version: "${nextVersion}"$`, "m"));
      assert.match(yaml, /^manifest_version: 2$/m);
    }

    const staleCheck = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(staleCheck.status, 0);
    assert.match(staleCheck.stderr, new RegExp(`README\\.md:\\d+: releaseVersion statement is ${oldVersion}`));
    assert.match(staleCheck.stderr, new RegExp(`CONTRIBUTING\\.md:\\d+: releaseVersion statement is ${oldVersion}`));

    const readmePath = join(dir, "README.md");
    writeFileSync(
      readmePath,
      readFileSync(readmePath, "utf8").replace(
        `\`releaseVersion\`, currently ${oldVersion},`,
        `\`releaseVersion\`, currently ${nextVersion},`,
      ),
    );
    const contributingPath = join(dir, "CONTRIBUTING.md");
    writeFileSync(
      contributingPath,
      readFileSync(contributingPath, "utf8").replace(
        `\`releaseVersion\` in \`catalog/plugins.json\`, currently \`${oldVersion}\`.`,
        `\`releaseVersion\` in \`catalog/plugins.json\`, currently \`${nextVersion}\`.`,
      ),
    );

    const checkRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.equal(checkRes.status, 0, checkRes.stderr);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("check-plugin-surfaces reports stale release statements and version mismatches", () => {
  const dir = makeWorkspaceCopy();
  try {
    const readmePath = join(dir, "README.md");
    const origReadme = readFileSync(readmePath, "utf8");
    writeFileSync(
      readmePath,
      origReadme.replace(/`releaseVersion`, currently [^,\s]+,/, "`releaseVersion`, currently 0.0.1,"),
    );
    const readmeRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(readmeRes.status, 0);
    assert.match(readmeRes.stderr, /README\.md:\d+: releaseVersion statement is 0\.0\.1/);
    writeFileSync(readmePath, origReadme);

    const contribPath = join(dir, "CONTRIBUTING.md");
    const origContrib = readFileSync(contribPath, "utf8");
    writeFileSync(
      contribPath,
      origContrib.replace(
        /`releaseVersion` in `catalog\/plugins\.json`, currently `[^`]+`\./,
        "`releaseVersion` in `catalog/plugins.json`, currently `0.0.1`.",
      ),
    );
    const contribRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(contribRes.status, 0);
    assert.match(contribRes.stderr, /CONTRIBUTING\.md:\d+: releaseVersion statement is 0\.0\.1/);
    writeFileSync(contribPath, origContrib);

    const claudeManifestPath = join(dir, "plugins/dstack-core/.claude-plugin/plugin.json");
    const origManifest = readFileSync(claudeManifestPath, "utf8");
    const parsedManifest = JSON.parse(origManifest);
    parsedManifest.version = "0.0.1";
    writeFileSync(claudeManifestPath, `${JSON.stringify(parsedManifest, null, 2)}\n`);
    const manifestRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(manifestRes.status, 0);
    assert.match(
      manifestRes.stderr,
      /dstack-core: \.claude-plugin\/plugin\.json version is "0\.0\.1"/,
    );
    writeFileSync(claudeManifestPath, origManifest);

    const cursorMarketPath = join(dir, ".cursor-plugin/marketplace.json");
    const origCursor = readFileSync(cursorMarketPath, "utf8");
    const parsedCursor = JSON.parse(origCursor);
    parsedCursor.metadata.version = "0.0.1";
    writeFileSync(cursorMarketPath, `${JSON.stringify(parsedCursor, null, 2)}\n`);
    const cursorRes = runScript(dir, "check-plugin-surfaces.mjs");
    assert.notEqual(cursorRes.status, 0);
    assert.match(
      cursorRes.stderr,
      /\.cursor-plugin\/marketplace\.json: metadata\.version is "0\.0\.1"/,
    );
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
