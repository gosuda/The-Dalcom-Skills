import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { ROOT } from "../plugin-surfaces.mjs";

const root = mkdtempSync(join(tmpdir(), "dstack-catalog-"));
const read = (path) => readFileSync(join(root, path), "utf8");
function write(path, text) {
  mkdirSync(dirname(join(root, path)), { recursive: true });
  writeFileSync(join(root, path), text);
}

function files() {
  return new Map(readdirSync(root, { recursive: true, withFileTypes: true })
    .filter((file) => file.isFile())
    .map((file) => {
      const path = join(file.parentPath, file.name);
      return [path, readFileSync(path)];
    }));
}

function run(args, failure) {
  const [command, ...rest] = args;
  const result = spawnSync(command, rest, { cwd: root, encoding: "utf8", timeout: 15000 });
  if (result.error) throw result.error;
  assert.equal(result.status, failure ? 1 : 0, `${args.join(" ")}\n${result.stderr}`);
  if (failure) assert.match(result.stderr, failure);
  return result.stdout;
}

const pluginRender = [process.execPath, "scripts/render-plugin-surfaces.mjs"];
const pluginCheck = [process.execPath, "scripts/check-plugin-surfaces.mjs"];
const skillRender = [process.execPath, "scripts/render-skill-manifests.mjs"];
const routeCheck = [process.execPath, "scripts/check-skill-routes.mjs"];
const python = ["uv", "run", "--offline", "--no-project", "python"];
const frontmatter = [...python, "scripts/check-skill-frontmatter.py"];
const core = "plugins/dstack-core";
const native = "plugins/dstack-native";
const guide = `${core}/skills/dstack-guide`;
const reference = `${guide}/references/dstack-native.md`;
const routes = "`/skill:ordinary`, `/skill:explicit` (user only) and `/skill:<slug>`.";
const catalogPath = "catalog/plugins.json";
const catalog = JSON.parse(readFileSync(join(ROOT, catalogPath), "utf8"));
catalog.entries = catalog.entries.filter(({ directory }) => [core, native].includes(directory))
  .map((entry, i) => ({ ...entry, index: i + 1 }));
const release = catalog.releaseVersion;
const [major, minor, patch] = release.split(".");
const next = `${major}.${minor}.${Number(patch) + 1}`;
const ordinary = `${native}/skills/ordinary`;
const explicit = `${native}/skills/explicit`;
const description = 'Use when testing the letter A, a literal \\n and "quotes".';
const example = String.raw`"Use when testing the letter \u0041, a literal \\n and \"quotes\"."`;
const quoted = "Use when it's an explicit human choice.";

try {
  for (const file of ["README.md", "CONTRIBUTING.md", "LICENSE", "licenses/NOTICE", ...[pluginRender, pluginCheck, skillRender, routeCheck, frontmatter].map((args) => args.at(-1)), "scripts/plugin-surfaces.mjs"])
    cpSync(join(ROOT, file), join(root, file));
  write(catalogPath, JSON.stringify(catalog));
  write(`${guide}/SKILL.md`, "---\nname: dstack-guide\ndescription: Use when selecting the appropriate skill.\n---\n");
  write(reference, routes);
  write(`${ordinary}/SKILL.md`, `---\r\nname: ordinary\r\ndescription: ${example}\r\n---\r\n`);
  write(`${explicit}/SKILL.md`, "---\nname: explicit\ndescription: 'Use when it''s an explicit human choice.'\ndisable-model-invocation: TRUE\n---\n");
  run(frontmatter);
  run(skillRender);
  run(routeCheck);
  run(pluginRender);
  run(pluginCheck);
  assert.doesNotMatch(read(`${native}/README.md`), /hermes plugins install/);
  assert.match(read(`${native}/README.md`), /gh skill install .*plugins\/dstack-native\/skills/);
  assert.match(read(`${core}/README.md`), /hermes plugins install .*plugins\/dstack-core --enable/);
  const registrations = JSON.parse(run([...python, "-c", `
import json
from pathlib import Path
from runpy import run_path

class Context:
    def register_skill(self, name: str, path: Path, description: str) -> None:
        assert path.is_file()
        records.append([name, description])

records: list[list[str]] = []
run_path("${native}/__init__.py")["register"](Context())
print(json.dumps(records))
`]));
  assert.deepEqual(registrations, [["explicit", quoted], ["ordinary", description]]);
  for (const [dir, want] of [[ordinary, description], [explicit, quoted]]) {
    const raw = /^  short_description: (.*)$/m.exec(read(`${dir}/agents/openai.yaml`))[1];
    assert.equal(JSON.parse(raw), want);
  }

  for (const releaseVersion of [undefined, "", 123, "1.02.3", "3.4", "3.4.5 extra"]) {
    write(catalogPath, JSON.stringify({ ...catalog, releaseVersion }));
    const before = files();
    run(pluginRender, /releaseVersion/);
    assert.deepEqual(files(), before);
  }
  write(catalogPath, JSON.stringify({ ...catalog, releaseVersion: next }));
  const schema = JSON.parse(read(".kimi-plugin/marketplace.json")).version;
  run(pluginRender);
  run(pluginCheck, /README\.md:\d+/);
  write("README.md", read("README.md").replace(release, next));
  run(pluginCheck, /CONTRIBUTING\.md:\d+/);
  write("CONTRIBUTING.md", read("CONTRIBUTING.md").replace(release, next));
  run(pluginCheck);
  run([...pluginRender, "--check"]);
  assert.equal(JSON.parse(read(".kimi-plugin/marketplace.json")).version, schema);
  for (const [path, bytes] of files()) {
    if (path.endsWith("/plugin.json")) assert.equal(JSON.parse(bytes).version, next);
    if (path.endsWith("/plugin.yaml")) assert.equal(JSON.parse(/^version: (.+)$/m.exec(bytes)[1]), next);
  }
  for (const path of [`${native}/.cursor-plugin/plugin.json`, `${core}/plugin.yaml`, ".kimi-plugin/marketplace.json"]) {
    const original = read(path);
    write(path, original.replace(next, release));
    run(pluginCheck, /version does not match/);
    write(path, original);
  }

  for (const [line, error] of [
    [routes.replace("`/skill:ordinary`", ""), /ordinary.*no route/],
    [routes.replace(" (user only)", ""), /dstack-native\.md:1: .*explicit/],
    [routes.replace("ordinary`", "ordinary` (user only)"), /dstack-native\.md:1: .*ordinary/],
    [routes + " `/skill:explicit`", /dstack-native\.md:1: .*explicit/],
  ]) {
    write(reference, line);
    run(routeCheck, error);
  }
  write(reference, routes);

  const skill = `${ordinary}/SKILL.md`;
  const original = read(skill);
  write(skill, original.replace("\\u0041", "\\x41"));
  write(`${explicit}/agents/openai.yaml`, "stale");
  const before = files();
  run(frontmatter, /ordinary.*description/);
  run(routeCheck, /ordinary.*frontmatter/);
  run(skillRender, /ordinary/);
  run(pluginRender, /SyntaxError/);
  assert.deepEqual(files(), before);
  write(skill, original);
  run(skillRender);

  const nested = `${ordinary}/references/more/depth`;
  write(`${nested}/notes.md`, "Reference");
  run(routeCheck);
  for (const [path, error] of [
    [`${nested}/SKILL.md`, /ordinary\/references\/more\/depth\/SKILL\.md/],
    [`${core}/skills/ordinary/SKILL.md`, /duplicate skill ordinary/],
  ]) {
    write(path, original);
    const prior = files();
    for (const command of [routeCheck, pluginCheck, pluginRender, skillRender]) run(command, error);
    assert.deepEqual(files(), prior);
    rmSync(join(root, path));
  }
  console.log("Catalog releases, skill layout, guide routes and Hermes registration passed.");
} finally {
  rmSync(root, { recursive: true, force: true });
}
