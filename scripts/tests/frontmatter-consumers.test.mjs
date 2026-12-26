import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import {
  ROOT,
  HERMES_PLUGIN_ENTRY,
  parseExplicitBoolean,
  parseFrontmatter,
  parseScalar,
} from "../plugin-surfaces.mjs";

const DESC_UNICODE = String.raw`description: "Use when \u0041 sample is ready. Not for other uses."`;
const DESC_COMPLEX = String.raw`description: "Use when \u0041 sample and \\n literal and \"quoted\" text are ready. Not for other uses."`;
const DESC_SINGLE = `description: 'Use when it''s ready. Not for other uses.'`;
const DESC_X = String.raw`description: "Use when \x41 sample is ready. Not for other uses."`;
const COMPLEX_DECODED =
  'Use when A sample and \\n literal and "quoted" text are ready. Not for other uses.';
const COMPLEX_FIRST_SENTENCE =
  'Use when A sample and \\n literal and "quoted" text are ready.';

function skillText(slug, descriptionLine, { eol = "\n", setting = "" } = {}) {
  const lines = ["---", `name: ${slug}`, descriptionLine];
  if (setting) lines.push(setting);
  lines.push("---", "");
  return lines.join(eol);
}

test("shared Node decoder decodes supported escapes exactly once and rejects unsupported forms", () => {
  assert.equal(parseScalar(String.raw`"Use when \u0041 sample is ready."`), "Use when A sample is ready.");
  assert.equal(parseScalar(String.raw`"Use when \\n literal is ready."`), "Use when \\n literal is ready.");
  assert.equal(parseScalar(String.raw`"Use when \"quoted\" text is ready."`), 'Use when "quoted" text is ready.');
  assert.equal(parseScalar(String.raw`"a \/ b"`), "a / b");
  assert.equal(parseScalar(String.raw`"a \b\f\r\t b"`), "a \b\f\r\t b");
  assert.equal(parseScalar(`'Use when it''s ready.'`), "Use when it's ready.");

  const unsupported = [
    String.raw`"a \x41 b"`,
    String.raw`"a \U00000041 b"`,
    String.raw`"a \a b"`,
    String.raw`"a \e b"`,
    String.raw`"a \q b"`,
    String.raw`"a \u041 b"`,
    String.raw`"a \ud800 b"`,
    String.raw`"a \uD83D\uDE00 b"`,
    '"unterminated',
    "'unterminated",
    '"a" stray',
    "'a' stray",
    '"a \tb"',
  ];
  for (const raw of unsupported) {
    assert.throws(() => parseScalar(raw), /escape|scalar|control/, raw);
  }
});

test("Node frontmatter decoding is identical for LF and CRLF and keeps the unquoted boolean rule", () => {
  const lf = skillText("x", DESC_UNICODE);
  const crlf = lf.replaceAll("\n", "\r\n");
  const want = "Use when A sample is ready. Not for other uses.";
  assert.equal(parseFrontmatter(lf).description, want);
  assert.equal(parseFrontmatter(crlf).description, want);
  assert.equal(parseExplicitBoolean("TRUE"), true);
  assert.equal(parseExplicitBoolean("False"), false);
  assert.throws(() => parseExplicitBoolean('"true"'), /invalid boolean/);
  assert.throws(() => parseExplicitBoolean("'true'"), /invalid boolean/);
});

function runFrontmatterChecker(descriptionLine, eol = "\n") {
  const root = mkdtempSync(join(tmpdir(), "dalcom-frontmatter-check-"));
  try {
    mkdirSync(join(root, "scripts"));
    mkdirSync(join(root, "catalog"));
    const skillsDir = join(root, "plugins/fixture/skills/askme");
    mkdirSync(skillsDir, { recursive: true });
    copyFileSync(
      join(ROOT, "scripts/check-skill-frontmatter.py"),
      join(root, "scripts/check-skill-frontmatter.py"),
    );
    writeFileSync(
      join(root, "catalog/plugins.json"),
      JSON.stringify({
        schema: "odin-plugin-catalog/v1",
        entries: [{ id: "fixture", directory: "plugins/fixture" }],
      }),
    );
    writeFileSync(join(skillsDir, "SKILL.md"), skillText("askme", descriptionLine, { eol }));
    return spawnSync("python3", [join(root, "scripts/check-skill-frontmatter.py")], {
      cwd: root,
      encoding: "utf8",
    });
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

test("authoring checker accepts only the portable escape subset for LF and CRLF", () => {
  const accepted = [
    DESC_UNICODE,
    DESC_COMPLEX,
    DESC_SINGLE,
    String.raw`description: "Use when a \/ b \b\f\r\t sample is ready."`,
    "description: Use when a plain sample is ready. Not for other uses.",
  ];
  for (const line of accepted) {
    const res = runFrontmatterChecker(line);
    assert.equal(res.status, 0, `${line}: ${res.stderr}`);
    assert.match(res.stdout, /1 skill\(s\) ok/);
  }
  const crlf = runFrontmatterChecker(DESC_UNICODE, "\r\n");
  assert.equal(crlf.status, 0, crlf.stderr);

  const rejected = [
    DESC_X,
    String.raw`description: "Use when \U00000041 sample is ready."`,
    String.raw`description: "Use when \a sample is ready."`,
    String.raw`description: "Use when \u041 sample is ready."`,
    String.raw`description: "Use when \ud800 sample is ready."`,
    'description: "Use when a\tb sample is ready."',
  ];
  for (const line of rejected) {
    const res = runFrontmatterChecker(line);
    assert.equal(res.status, 1, `${line}: expected rejection`);
    assert.match(res.stderr, /escape|control/);
  }
  const crlfRejected = runFrontmatterChecker(DESC_X, "\r\n");
  assert.equal(crlfRejected.status, 1);
  assert.match(crlfRejected.stderr, /unsupported escape/);
});

test("authoring checker self-test passes on the shipped script", () => {
  const res = spawnSync("python3", [join(ROOT, "scripts/check-skill-frontmatter.py"), "--self-test"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(res.status, 0, res.stderr);
  assert.match(res.stdout, /self-test: \d+\/\d+ passed/);
});

function makeRenderWorkspace(skills) {
  const root = mkdtempSync(join(tmpdir(), "dalcom-render-frontmatter-"));
  mkdirSync(join(root, "scripts"));
  mkdirSync(join(root, "catalog"));
  for (const file of ["scripts/render-skill-manifests.mjs", "scripts/plugin-surfaces.mjs"])
    copyFileSync(join(ROOT, file), join(root, file));
  writeFileSync(
    join(root, "catalog/plugins.json"),
    JSON.stringify({
      schema: "odin-plugin-catalog/v1",
      releaseVersion: "0.1.0",
      entries: [{ index: 1, id: "fixture", directory: "plugins/fixture" }],
    }),
  );
  for (const [slug, text] of Object.entries(skills)) {
    const dir = join(root, "plugins/fixture/skills", slug);
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, "SKILL.md"), text);
  }
  return root;
}

function runRender(root, only) {
  return spawnSync(
    process.execPath,
    [join(root, "scripts/render-skill-manifests.mjs"), ...(only ? ["--only", only] : [])],
    { cwd: root, encoding: "utf8" },
  );
}

test("manifest renderer decodes supported escapes over CRLF and honors unquoted TRUE", () => {
  const root = makeRenderWorkspace({
    "escape-good": skillText("escape-good", DESC_COMPLEX, {
      eol: "\r\n",
      setting: "disable-model-invocation: TRUE",
    }),
  });
  try {
    const res = runRender(root, "escape-good");
    assert.equal(res.status, 0, res.stderr);
    const manifest = readFileSync(
      join(root, "plugins/fixture/skills/escape-good/agents/openai.yaml"),
      "utf8",
    );
    const short = /^  short_description: (.+)$/m.exec(manifest);
    assert.ok(short, "missing short_description");
    assert.equal(JSON.parse(short[1]), COMPLEX_FIRST_SENTENCE);
    assert.match(manifest, /^  allow_implicit_invocation: false$/m);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test("manifest renderer writes nothing when any target uses an unsupported escape", () => {
  const plain = (slug) =>
    skillText(slug, "description: Use when the good sample is ready for testing today. Not for other uses.");
  const root = makeRenderWorkspace({
    "aaa-good": plain("aaa-good"),
    "mmm-bad": skillText("mmm-bad", DESC_X),
    "zzz-good": plain("zzz-good"),
  });
  try {
    const res = runRender(root);
    assert.equal(res.status, 1, res.stdout);
    assert.match(res.stderr, /mmm-bad[^\n]*unsupported escape/);
    for (const slug of ["aaa-good", "mmm-bad", "zzz-good"]) {
      assert.equal(
        existsSync(join(root, `plugins/fixture/skills/${slug}/agents/openai.yaml`)),
        false,
        `${slug}: manifest must not be written`,
      );
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test("route checker self-test covers escape decoding, CRLF, rejection and boolean policy", () => {
  const res = spawnSync(process.execPath, [join(ROOT, "scripts/check-skill-routes.mjs"), "--self-test"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(res.status, 0, res.stderr);
  assert.match(res.stdout, /check-skill-routes self-test/);
});

function runHermesRegistration(skills) {
  const root = mkdtempSync(join(tmpdir(), "dalcom-hermes-frontmatter-"));
  try {
    writeFileSync(join(root, "plugin.py"), HERMES_PLUGIN_ENTRY);
    for (const [slug, text] of Object.entries(skills)) {
      const dir = join(root, "skills", slug);
      mkdirSync(dir, { recursive: true });
      writeFileSync(join(dir, "SKILL.md"), text);
    }
    writeFileSync(
      join(root, "runner.py"),
      [
        "import importlib.util, json, sys",
        "from pathlib import Path",
        "plugin = Path(sys.argv[1])",
        'spec = importlib.util.spec_from_file_location("hermes_entry", plugin / "plugin.py")',
        "mod = importlib.util.module_from_spec(spec)",
        "spec.loader.exec_module(mod)",
        "class Ctx:",
        "    def register_skill(self, name, path, description):",
        '        print(name + "\\t" + json.dumps(description, ensure_ascii=False))',
        "mod.register(Ctx())",
        "",
      ].join("\n"),
    );
    const res = spawnSync("python3", [join(root, "runner.py"), root], {
      cwd: root,
      encoding: "utf8",
    });
    assert.equal(res.status, 0, res.stderr);
    return res.stdout
      .trimEnd()
      .split("\n")
      .filter(Boolean)
      .map((line) => {
        const tab = line.indexOf("\t");
        return [line.slice(0, tab), JSON.parse(line.slice(tab + 1))];
      });
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

test("Hermes registration decodes the portable subset and one bad skill does not suppress siblings", () => {
  const registered = runHermesRegistration({
    "aaa-bad": skillText("aaa-bad", DESC_X),
    "bbb-good": skillText("bbb-good", DESC_COMPLEX),
    "ccc-single": skillText("ccc-single", DESC_SINGLE, { eol: "\r\n" }),
    "ddd-plain": skillText(
      "ddd-plain",
      "description: Use when a plain sample is ready. Not for other uses.",
    ),
  });
  assert.deepEqual(registered, [
    ["bbb-good", COMPLEX_DECODED],
    ["ccc-single", "Use when it's ready. Not for other uses."],
    ["ddd-plain", "Use when a plain sample is ready. Not for other uses."],
  ]);
});
