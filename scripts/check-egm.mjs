#!/usr/bin/env node
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { ROOT, loadCatalog, skillRows } from "./plugin-surfaces.mjs";

const REGISTERED = [
  ...["audit-project", "autopilot", "autoplan", "autowatch", "brainstorm", "docs-practices", "doubt-driven", "exhaustive", "from-first-principle", "grill-core", "ideate-multiple-agents", "parallel-launch", "parallel-review", "plan-review", "plans", "plans-complete", "resolve", "resolve-pr-comments", "review-fix-loop", "reviews", "security-review", "skill-scanner", "spec-driven", "subagent-driven", "tests-purge-unneeded"].map((slug) => `dstack-core/${slug}`),
  ...["bakeoff", "council", "cross-critique", "decision-rationale-gaps", "design-gate-brainstorming", "prism"].map((slug) => `dstack-planning/${slug}`),
  ...["cybernetic-loop", "diamond-task", "guardrail-carve-run", "implement-spec", "partition-scopes-to-subagents"].map((slug) => `dstack-run/${slug}`),
  ...["c-security-review", "function-audit-context-analyzer", "security-finding-verification", "smart-contract-secure-workflow", "triage-security-finding"].map((slug) => `dstack-security/${slug}`),
  ...["accessibility-engineering", "fixed-view-visual-benchmark", "frontend-fidelity-rebuild", "thumbnail-accuracy-scorecard"].map((slug) => `dstack-design/${slug}`),
  ...["automaintain", "gate-and-merge", "modernize", "watch-and-repair-pr"].map((slug) => `dstack-git/${slug}`),
  ...["dedup-skills", "model-challenge", "model-retuning", "review-plugin-submission"].map((slug) => `dstack-skills/${slug}`),
  ...["benchmark-checklist", "optimize-extremely"].map((slug) => `dstack-performance/${slug}`),
  ...["deep-research", "drift-detect"].map((slug) => `dstack-research/${slug}`),
  ...["interrogate", "perspective-complete-review"].map((slug) => `dstack-review/${slug}`),
  "dstack-code/slicing-code-context",
  "dstack-rust/rust-unsafe",
  "dstack-testing/tests-advanced",
];
const REGISTERED_SET = new Set(REGISTERED);
const EVALUATOR_REFERENCES = [
  "agent-evals.md",
  "metamorphic-testing.md",
  "differential-testing.md",
  "formal-verification-skill.md",
];
const VENDORED_FILES = new Set([
  "plugins/dstack-planning/skills/let-fate-decide/references/INTERPRETATION_GUIDE.md",
  "plugins/dstack-planning/skills/let-fate-decide/references/TECHNICAL_CONTEXT_LENSES.md",
]);
const ROLE_WORDS = /review|worker|isolation|independent|assessment|verdict|goldfish|handoff|retry|failure|judge|critic|round|stage/i;
const NEW_WORKER = /(?:new|separate)\s+read-only\s+(?:reviewer|worker)|new\s+independent\s+reviewer/;
const LIMITED_INPUTS = /artifact, rubric and sources only|neutral brief, criteria and referenced paths only|(?:only|limited to)[^.\n;]*(?:artifact|brief)[^.\n;]*(?:rubric|criteria)[^.\n;]*(?:source|path)/;
const NO_SELF_REVIEW = /never self-review|no same-context substitution|never substitute self-review|do not review your own work|never review your own work/;
const PROHIBITION = /never|do not|don't|cannot|can't|must not|forbid|forbidden|refuse|prohibit|not for|no same-context substitution|not allowed/;

function normalize(text) {
  return text
    .toLowerCase()
    .replace(/[“”]/g, '"')
    .replace(/[‘’]/g, "'")
    .replace(/[‐‑‒–—―]/g, "-")
    .replace(/`/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function bodyWithoutFrontmatter(text) {
  if (!text.startsWith("---\n")) return text;
  const end = text.indexOf("\n---", 4);
  if (end === -1) return text;
  const closeEnd = text.indexOf("\n", end + 1);
  return closeEnd === -1 ? "" : text.slice(closeEnd + 1);
}

function proseLines(text) {
  const lines = [];
  let fenced = false;
  for (const [index, original] of bodyWithoutFrontmatter(text).split("\n").entries()) {
    if (/^\s*(?:```|~~~)/.test(original)) {
      fenced = !fenced;
      continue;
    }
    if (!fenced) lines.push({ number: index + 1, text: normalize(original) });
  }
  return lines;
}

function sections(file) {
  const result = [];
  let current = { heading: "", lines: [] };
  for (const line of proseLines(file.text)) {
    if (/^#{1,6}\s/.test(line.text)) {
      if (current.lines.length) result.push(current);
      current = { heading: line.text, lines: [line] };
    } else {
      current.lines.push(line);
    }
  }
  if (current.lines.length) result.push(current);
  return result;
}

function sectionText(section) {
  return section.lines.map((line) => line.text).join("\n");
}

function relevantSections(file) {
  return sections(file).filter((section) => {
    const text = sectionText(section);
    return ROLE_WORDS.test(section.heading) || NEW_WORKER.test(text) || /independent review|self-review|parent-turn|host-instructions/.test(text);
  });
}

function clauses(file) {
  return proseLines(file.text).flatMap((line) =>
    line.text.split(/[;.!?]+/).map((text) => ({ number: line.number, text: text.trim() })).filter((clause) => clause.text),
  );
}

function isProhibited(text) {
  return PROHIBITION.test(text);
}

function errorFor(root, file, line, rule, detail) {
  return { path: relative(root, file.path), line, rule, detail };
}

function readMarkdownFiles(root, key) {
  const [plugin, slug] = key.split("/");
  const directory = join(root, "plugins", plugin, "skills", slug);
  const skillPath = join(directory, "SKILL.md");
  if (!existsSync(skillPath)) throw new Error(`${key}: missing SKILL.md`);
  const paths = [skillPath];
  const references = join(directory, "references");
  const walk = (current) => {
    if (!existsSync(current)) return;
    for (const entry of readdirSync(current, { withFileTypes: true })) {
      const path = join(current, entry.name);
      if (entry.isDirectory()) walk(path);
      else if (entry.isFile() && entry.name.endsWith(".md")) paths.push(path);
    }
  };
  walk(references);
  if (key === "dstack-testing/tests-advanced") {
    for (const name of EVALUATOR_REFERENCES) {
      const path = join(references, name);
      if (!existsSync(path)) throw new Error(`${key}: missing required reference ${name}`);
    }
  }
  return paths
    .filter((path) => !VENDORED_FILES.has(relative(root, path)))
    .map((path) => ({ path, text: readFileSync(path, "utf8") }));
}

function checkRegistered(root, key, files) {
  const relevant = files.flatMap((file) => relevantSections(file).map((section) => ({ file, section })));
  const text = relevant.map(({ section }) => sectionText(section)).join("\n");
  const first = relevant[0] || { file: files[0], section: { lines: [{ number: 1 }] } };
  const at = (rule) => errorFor(root, first.file, first.section.lines[0]?.number || 1, rule, `${key}: ${rule}`);
  const errors = [];
  if (!NEW_WORKER.test(text)) errors.push(at("new-worker"));
  if (!LIMITED_INPUTS.test(text)) errors.push(at("limited-inputs"));
  if (!/parent-turn\s*:/.test(text)) errors.push(at("parent-turn"));
  if (!/host-instructions\s*:/.test(text)) errors.push(at("host-instructions"));
  if (!/retry once|one retry|retry[^.\n;]*once/.test(text)) errors.push(at("retry-once"));
  if (!/not run/.test(text) || !/fail|unavailable|missing|cannot|unable/.test(text)) errors.push(at("not-run-on-failure"));
  if (!NO_SELF_REVIEW.test(text)) errors.push(at("no-self-review"));
  if (/external (?:send|assessment|review)/.test(text) && !/approval|authorized|authorised|consent/.test(text)) errors.push(at("external-send-approval"));
  return errors;
}

function checkClauses(root, key, files) {
  const registered = REGISTERED_SET.has(key);
  const errors = [];
  for (const file of files) {
    for (const clause of clauses(file)) {
      const text = clause.text;
      if (/\begm\s*:\s*elephant-only\b/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "forbidden-header", "EGM: Elephant-only headers are not allowed"));
      }
      if (isProhibited(text)) continue;
      if (/\breview\s+inline\b|\b(?:adversarial|assessment|verdict)\b[^.;]*\binline\b/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "same-context-review", text));
      }
      if (/\bself-review\b|\breview your own work\b|\bjudge your own work\b|\bself-questioning\b/.test(text) && !/replace self-questioning/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "self-review-fallback", text));
      }
      if (/\b(?:reuse|resume|fork)\s+(?:the\s+)?(?:previous\s+|same\s+)?(?:reviewer|judge)\b/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "reviewer-reuse", text));
      }
      if (/\btreat not run as pass\b|\b(?:count|mark|report|regard)\s+(?:not run|missing coverage|missing review)[^.;]*\bpass\b/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "missing-review-pass", text));
      }
      if (!registered && /\bindependent (?:review|reviewer|pass)\b|\bseparate (?:read-only )?reviewer\b|\bnew read-only reviewer\b/.test(text)) {
        errors.push(errorFor(root, file, clause.number, "unregistered-independent-review", text));
      }
    }
  }
  return errors;
}

function scan(root) {
  const errors = [];
  let catalog;
  try {
    catalog = loadCatalog(root);
  } catch (error) {
    return [{ path: "catalog/plugins.json", line: 1, rule: "unreadable-input", detail: error.message }];
  }
  const skills = [];
  const seen = new Set();
  for (const entry of catalog.entries) {
    for (const slug of skillRows(entry)) {
      const key = `${entry.id}/${slug}`;
      if (seen.has(key)) {
        errors.push({ path: `${entry.directory}/skills/${slug}`, line: 1, rule: "duplicate-owner", detail: key });
        continue;
      }
      seen.add(key);
      skills.push({ key, entry, slug });
    }
  }
  const present = new Set(skills.map(({ key }) => key));
  for (const key of REGISTERED) {
    if (!present.has(key)) {
      const [plugin, slug] = key.split("/");
      errors.push({ path: `plugins/${plugin}/skills/${slug}/SKILL.md`, line: 1, rule: "unreadable-input", detail: `${key}: required registered skill is missing` });
    }
  }
  for (const { key } of skills) {
    let files;
    try {
      files = readMarkdownFiles(root, key);
    } catch (error) {
      const [plugin, slug] = key.split("/");
      errors.push({ path: `plugins/${plugin}/skills/${slug}/SKILL.md`, line: 1, rule: "unreadable-input", detail: error.message });
      continue;
    }
    if (REGISTERED_SET.has(key)) errors.push(...checkRegistered(root, key, files));
    errors.push(...checkClauses(root, key, files));
  }
  return errors;
}

function validBody(slug) {
  return `---\nname: ${slug}\ndescription: Use when assessing a bounded artifact.\n---\n\n## Independent review\nStart a new read-only reviewer for each independent pass.\nGive the reviewer artifact, rubric and sources only; strip author rationale.\nReport parent-turn: verified and host-instructions: excluded.\nRetry once with a new worker if the review fails; record not run when unavailable.\nNever self-review and never fork or resume a reviewer.\nExternal sends require approval.\n`;
}

function alternativeBody(slug) {
  return `---\nname: ${slug}\ndescription: Use when assessing a bounded artifact.\n---\n\n## Worker handoff\nUse a separate read-only worker for each independent pass.\nSend neutral brief, criteria and referenced paths only; exclude author reasoning.\nDo not fork or reuse a reviewer.\nRecord \`parent-turn: verified\` and \`host-instructions: excluded\`.\nUse one retry after a failed response; record not run if the worker is unavailable.\nNo same-context substitution is allowed.\n`;
}

function makeFixture(root) {
  const plugins = [...new Set(REGISTERED.map((key) => key.split("/")[0]))];
  mkdirSync(join(root, "catalog"), { recursive: true });
  writeFileSync(join(root, "catalog/plugins.json"), JSON.stringify({
    schema: "odin-plugin-catalog/v1",
    entries: plugins.map((id, index) => ({ index: index + 1, id, directory: `plugins/${id}` })),
  }));
  for (const key of REGISTERED) {
    const [plugin, slug] = key.split("/");
    const directory = join(root, "plugins", plugin, "skills", slug);
    mkdirSync(directory, { recursive: true });
    writeFileSync(join(directory, "SKILL.md"), validBody(slug));
    if (key === "dstack-testing/tests-advanced") {
      mkdirSync(join(directory, "references"), { recursive: true });
      for (const name of EVALUATOR_REFERENCES) writeFileSync(join(directory, "references", name), "## Independent evaluator\nStart a new read-only reviewer.\nGive artifact, rubric and sources only; strip author rationale.\nReport parent-turn: verified and host-instructions: excluded.\nRetry once after failure; record not run when unavailable.\nNever self-review and never fork or resume.\n");
    }
  }
  const ordinary = join(root, "plugins/dstack-core/skills/ordinary-work");
  mkdirSync(ordinary, { recursive: true });
  writeFileSync(join(ordinary, "SKILL.md"), "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun the build and inspect the result.\n");
}

function runChecker(root) {
  return spawnSync(process.execPath, ["scripts/check-egm.mjs"], { cwd: root, encoding: "utf8", timeout: 3000 });
}

function selfTest() {
  const root = mkdtempSync(join(tmpdir(), "dstack-egm-"));
  try {
    mkdirSync(join(root, "scripts"));
    for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(root, "scripts", name));
    makeFixture(root);
    const target = join(root, "plugins/dstack-core/skills/audit-project/SKILL.md");
    const ordinary = join(root, "plugins/dstack-core/skills/ordinary-work/SKILL.md");
    const original = new Map();
    const change = (path, content) => {
      if (!original.has(path)) original.set(path, existsSync(path) ? readFileSync(path, "utf8") : null);
      writeFileSync(path, content);
    };
    const remove = (path) => {
      if (!original.has(path)) original.set(path, existsSync(path) ? readFileSync(path, "utf8") : null);
      rmSync(path, { force: true });
    };
    const restore = () => {
      for (const [path, content] of original) {
        if (content === null) rmSync(path, { force: true });
        else writeFileSync(path, content);
      }
      original.clear();
    };
    const check = (name, expected, rule, mutate = () => {}) => {
      mutate();
      const result = runChecker(root);
      assert.equal(result.status, expected, `${name}: ${result.stderr}`);
      if (rule) assert.match(result.stderr, new RegExp(rule), `${name}: intended rule was not reported`);
      restore();
      process.stdout.write(`PASS: ${name}\n`);
    };
    check("ordinary work without labels", 0);
    check("alternative isolated wording and inline code", 0, null, () => change(target, alternativeBody("audit-project")));
    check("prohibitions are not violations", 0, null, () => change(target, `${validBody("audit-project")}\nNever run review inline. Do not reuse a reviewer. Do not treat not run as pass.\n`));
    check("unrelated inline work stays local", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun the formatter inline and execute tests inline.\n"));
    check("forbidden EGM header", 1, "forbidden-header", () => change(ordinary, `${readFileSync(ordinary, "utf8")}\nEGM: Elephant-only\n`));
    const missing = [
      ["new-worker", "new read-only reviewer", "former reviewer"],
      ["limited-inputs", "artifact, rubric and sources only", "unbounded inputs"],
      ["parent-turn", "parent-turn:", "turn:"],
      ["host-instructions", "host-instructions:", "instructions:"],
      ["retry-once", "retry once", "retry later"],
      ["not-run-on-failure", "not run", "unavailable"],
      ["no-self-review", "never self-review", "keep the parent as judge"],
    ];
    for (const [rule, from, to] of missing) check(`missing ${rule}`, 1, rule, () => change(target, validBody("audit-project").replace(new RegExp(from, "i"), to)));
    check("reused reviewer in a reference", 1, "reviewer-reuse", () => {
      const path = join(root, "plugins/dstack-core/skills/audit-project/references/reuse.md");
      mkdirSync(dirname(path), { recursive: true });
      change(path, "Reuse the previous reviewer for this pass.\n");
    });
    check("not run cannot be treated as pass", 1, "missing-review-pass", () => change(target, `${validBody("audit-project")}\nTreat not run as PASS.\n`));
    check("self-review fallback is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nNever run review inline; if unavailable, proceed on self-review.\n`));
    check("unregistered independent role needs a scope decision", 1, "unregistered-independent-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nUse an independent reviewer for this change.\n"));
    check("missing evaluator reference is unreadable", 1, "unreadable-input", () => remove(join(root, "plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md")));
    check("clean control after restoration", 0);
    process.stdout.write("check-egm self-test: all synthetic families passed\n");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

const args = process.argv.slice(2);
if (args.includes("--self-test")) {
  selfTest();
  process.exit(0);
}
if (args.length) {
  process.stderr.write("usage: node scripts/check-egm.mjs [--self-test]\n");
  process.exit(2);
}
const findings = scan(ROOT);
for (const finding of findings) process.stderr.write(`${finding.path}:${finding.line}: ${finding.rule}: ${finding.detail}\n`);
if (findings.length) process.exit(1);
process.stdout.write(`check-egm: ${REGISTERED.length} registered review owners, no violations\n`);
