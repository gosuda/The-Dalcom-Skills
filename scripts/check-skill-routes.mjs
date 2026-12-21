import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { ROOT, loadCatalog, skillRows, parseFrontmatterRaw, parseScalar, parseExplicitBoolean } from "./plugin-surfaces.mjs";

const POINTER_RE = /(?:[:;,]|\() use `?([a-z0-9][a-z0-9*-]*[a-z0-9*])`?/g;
const ARTICLES = new Set(["a", "an", "the", "your", "its"]);
export function danglingPointers(descriptions, slugs) {
  const out = [];
  for (const [dir, description] of descriptions) {
    for (const m of description.matchAll(POINTER_RE)) {
      const target = m[1];
      if (ARTICLES.has(target)) continue;
      const rx = new RegExp(`^${target.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, "[a-z0-9-]*")}$`);
      if (![...slugs].some((s) => rx.test(s))) out.push([dir, target]);
    }
  }
  return out;
}

const MENTION_RE = /\/skill:([a-z0-9][a-z0-9-]*)(?:`|(?=[ \t]+\/skill:))( \(user only\))?/g;
const ROUTER_DIR = "plugins/dstack-core/skills/dstack-guide";

function guideErrors(files, policies) {
  const errors = [];
  const mentioned = new Set();
  for (const [path, text] of files) {
    for (const [index, line] of text.split(/\r\n?|\n/).entries()) {
      for (const [, slug, marker] of line.matchAll(MENTION_RE)) {
        const source = `${path}:${index + 1}: /skill:${slug}`;
        const policy = policies.get(slug);
        if (!policy) errors.push(`${source} names no skill`);
        else if (slug !== "dstack-guide" && policy.humanOnly !== Boolean(marker))
          errors.push(`${source} ${marker ? "has an unexpected" : "requires an adjacent"} (user only) marker`);
        mentioned.add(slug);
      }
    }
  }
  for (const [slug, { dir }] of policies) {
    if (slug !== "dstack-guide" && !mentioned.has(slug))
      errors.push(`${dir}/SKILL.md: /skill:${slug} has no route in ${ROUTER_DIR}`);
  }
  return errors;
}

const TRIGGERS = [
  "use when ",
  "use this ",
  "use for ",
  "use to ",
  "use after ",
  "use on ",
  "use during ",
  "runs /",
  "invoked ",
  "invoke ",
  "asks to ",
  "asks for ",
  "says ",
];

function descriptionIsRoutable(description, humanOnly) {
  return humanOnly || TRIGGERS.some((t) => description.toLowerCase().includes(t));
}

function routeFrontmatter(text) {
  const raw = parseFrontmatterRaw(text);
  if (raw === null) return null;
  try {
    const entries = Object.entries(raw).map(([key, value]) => ({
      path: key,
      value: parseScalar(value),
      quote: value.startsWith("'") || value.startsWith('"') ? value[0] : null,
      raw: value,
    }));
    const humanOnly = parseExplicitBoolean(raw["disable-model-invocation"]) ?? false;
    return { entries, humanOnly };
  } catch (e) {
    if (e instanceof SyntaxError || (e instanceof Error && e.message.startsWith("invalid boolean "))) return null;
    throw e;
  }
}

if (process.argv.includes("--self-test")) {
  const slugs = new Set(["design", "from-moat-perspective", "from-skeptic-perspective"]);
  const planted = new Map([
    ["p/skills/a", "Use when x. Not for picking: use design."],
    ["p/skills/b", "Use when y. Not for a seat take: use from-*-perspective seats."],
    ["p/skills/c", "Use when z (use design). Not for running it: use the mewt CLI."],
    ["p/skills/e", "Use when v. Not for seats: use nothing-*-here."],
    ["p/skills/d", "Use when w. Not for review: use no-such-skill."],
    ["p/skills/f", "Use when u. Not for review: use no-such-skill."],
  ]);
  const canonicalPairs = (records) => records.map((pair) => JSON.stringify(pair)).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  const sameCanonical = (got, want) => JSON.stringify(canonicalPairs(got)) === JSON.stringify(want);
  const pointers = danglingPointers(planted, slugs);
  const wantPointers = [
    '["p/skills/d","no-such-skill"]',
    '["p/skills/e","nothing-*-here"]',
    '["p/skills/f","no-such-skill"]',
  ];
  const mentions = guideErrors(
    new Map([["p/router.md", "Run `/skill:design`, then `/skill:no-such-skill` and `/skill:no-such-skill`."]]),
    new Map([["design", { dir: "p/skills/design", humanOnly: false }]]),
  );
  const mentionsOk = mentions.length === 2 && mentions.every((error) => error.includes("/skill:no-such-skill"));
  const policyText = (setting) => `---\nname: x\ndescription: Details without a routing phrase.\n${setting}---\n`;
  const policyOf = (text) => {
    return routeFrontmatter(text)?.humanOnly ?? "invalid";
  };
  const policyCases = [
    [policyText(""), false],
    ...["true", "True", "TRUE"].map((token) => [policyText(`disable-model-invocation: ${token}\n`), true]),
    ...["false", "False", "FALSE"].map((token) => [policyText(`disable-model-invocation: ${token}\n`), false]),
    [policyText("disable-model-invocation: true\n") + "disable-model-invocation: false\n", true],
    [policyText("disable-model-invocation: TRUE\n").replaceAll("\n", "\r\n"), true],
    [policyText("disable-model-invocation: true\n").replace(/---\n$/, "--- \t\n"), true],
    ...[
      "disable-model-invocation: yes\n",
      'disable-model-invocation: "true"\n',
      "disable-model-invocation: 'true'\n",
      "disable-model-invocation: tRue\n",
      "disable-model-invocation: true later\n",
      "disable-model-invocation: true # later\n",
      "disable-model-invocation: \n",
      "disable-model-invocation: true\ndisable-model-invocation: false\n",
      "  disable-model-invocation: true\n",
      "disable-model-invocation:true\n",
      "disable-model-invocation: true\n--- # end\n",
    ].map((setting) => [policyText(setting), "invalid"]),
  ];
  const policiesOk = policyCases.every(([text, want]) => policyOf(text) === want);
  const contradictionOk = descriptionIsRoutable("Details without a routing phrase.", policyOf(policyText("disable-model-invocation: TRUE\n"))) === true && descriptionIsRoutable("Details without a routing phrase.", policyOf(policyText("disable-model-invocation: FALSE\n"))) === false && descriptionIsRoutable("Use when details matter.", false) === true;
  const emptyHeader = routeFrontmatter("---\n---\nname: x\ndescription: Use when details matter.\ndisable-model-invocation: true\n---\n");
  const emptyHeaderOk = emptyHeader !== null && emptyHeader.entries.length === 0 && emptyHeader.humanOnly === false;
  const quotedName = routeFrontmatter("---\nname: 'x'\ndescription: Use when details matter.\n---\n")?.entries.find((e) => e.path === "name")?.value;
  const brokenQuoteOk = quotedName === "x" && routeFrontmatter("---\nname: 'x' stray\ndescription: Use when details matter.\n---\n") === null && routeFrontmatter('---\nname: "x" stray\ndescription: Use when details matter.\n---\n') === null;
  if (!sameCanonical(pointers, wantPointers) || !mentionsOk || !policiesOk || !contradictionOk || !emptyHeaderOk || !brokenQuoteOk) {
    process.stderr.write(
      `check-skill-routes self-test: dangling pointers ${JSON.stringify(pointers)}, dangling mentions ${JSON.stringify(mentions)} policy=${policiesOk} contradiction=${contradictionOk} emptyHeader=${emptyHeaderOk} brokenQuote=${brokenQuoteOk}\n`,
    );
    process.exit(1);
  }
  process.stdout.write(
    "check-skill-routes self-test: 6 planted descriptions, 3 dangling caught; 1 planted router line, 2 dangling mentions caught\n",
  );
  process.exit(0);
}

const errors = [];
const skills = loadCatalog().entries.flatMap((entry) =>
  skillRows(entry).map((slug) => [slug, `${entry.directory}/skills/${slug}`]),
);

const badName = [];
const badFrontmatter = [];
const parsed = new Map();
for (const [slug, dir] of skills) {
  const skillPath = join(ROOT, dir, "SKILL.md");
  if (!existsSync(skillPath)) {
    badFrontmatter.push(`${dir}: missing SKILL.md`);
    continue;
  }
  const fm = routeFrontmatter(readFileSync(skillPath, "utf8"));
  if (fm === null) {
    badFrontmatter.push(`${dir}: invalid frontmatter block`);
    continue;
  }
  parsed.set(dir, fm);
  const nameEntry = fm.entries.find((e) => e.path === "name");
  if (!nameEntry) {
    badFrontmatter.push(`${dir}: frontmatter has no name`);
    continue;
  }
  if (nameEntry.value !== slug) badName.push(`${dir}: name is ${nameEntry.value}`);
}
if (badFrontmatter.length)
  errors.push(
    `route-breaking frontmatter: ${badFrontmatter.slice(0, 5).join("; ")} (${badFrontmatter.length} total)`,
  );
if (badName.length)
  errors.push(
    `name/directory mismatches: ${badName.slice(0, 5).join("; ")} (${badName.length} total)`,
  );

const badQuote = [];
for (const [, dir] of skills) {
  const fm = parsed.get(dir);
  if (!fm) continue;
  for (const entry of fm.entries) {
    if (!entry.raw.includes(": ")) continue;
    if (entry.quote === "'") continue;
    if (entry.quote === '"')
      badQuote.push(`${dir}: double-quoted ': ' value; contract requires single quotes (${entry.path})`);
    else badQuote.push(`${dir}: unquoted frontmatter value contains ': ' (${entry.path})`);
  }
}
if (badQuote.length)
  errors.push(
    `': ' frontmatter values not single-quoted: ${badQuote.slice(0, 5).join("; ")} (${badQuote.length} total)`,
  );

const AGENT_SKILLS_DESCRIPTION_LIMIT = 1024;
const badDescription = [];
for (const [, dir] of skills) {
  const fm = parsed.get(dir);
  if (!fm) continue;
  const description = fm.entries.find((e) => e.path === "description")?.value;
  if (!description) {
    badDescription.push(`${dir}: frontmatter has no description`);
    continue;
  }
  if (description.length > AGENT_SKILLS_DESCRIPTION_LIMIT)
    badDescription.push(`${dir}: description ${description.length} chars, limit ${AGENT_SKILLS_DESCRIPTION_LIMIT}`);
  if (!descriptionIsRoutable(description, fm.humanOnly))
    badDescription.push(`${dir}: description states no trigger`);
}
if (badDescription.length)
  errors.push(
    `unroutable descriptions: ${badDescription.slice(0, 5).join("; ")} (${badDescription.length} total)`,
  );

const descriptions = new Map();
for (const [, dir] of skills) {
  const description = parsed.get(dir)?.entries.find((e) => e.path === "description")?.value;
  if (description) descriptions.set(dir, description);
}
const dangling = danglingPointers(descriptions, new Set(skills.map(([slug]) => slug))).map(
  ([dir, target]) => `${dir}: dangling pointer use ${target}`,
);
if (dangling.length)
  errors.push(`${dangling.slice(0, 5).join("; ")} (${dangling.length} total)`);

const routerReferences = readdirSync(join(ROOT, ROUTER_DIR, "references"))
  .filter((f) => f.endsWith(".md"))
  .map((f) => `references/${f}`);
const routerFiles = new Map(
  ["SKILL.md", ...routerReferences].map((rel) => [
    `${ROUTER_DIR}/${rel}`,
    readFileSync(join(ROOT, ROUTER_DIR, rel), "utf8"),
  ]),
);
const policies = new Map(skills.map(([slug, dir]) => [slug, { dir, humanOnly: parsed.get(dir)?.humanOnly }]));
const guide = guideErrors(routerFiles, policies);
if (guide.length)
  errors.push(`${guide.slice(0, 5).join("; ")} (${guide.length} total)`);

const byName = new Map();
const missingManifest = [];
for (const [, dir] of skills) {
  const manifestPath = join(ROOT, dir, "agents/openai.yaml");
  if (!existsSync(manifestPath)) {
    missingManifest.push(dir);
    continue;
  }
  const match = /^\s*display_name:\s*(.+)$/m.exec(readFileSync(manifestPath, "utf8"));
  if (!match) {
    missingManifest.push(dir);
    continue;
  }
  const name = match[1].trim().replace(/^["']|["']$/g, "");
  byName.set(name, [...(byName.get(name) ?? []), dir]);
}
if (missingManifest.length)
  errors.push(
    `missing display_name: ${missingManifest.slice(0, 5).join(", ")} (${missingManifest.length} total)`,
  );
const dupes = [...byName.entries()].filter(([, dirs]) => dirs.length > 1);
if (dupes.length)
  errors.push(
    `duplicate display_name: ${dupes
      .slice(0, 5)
      .map(([name, dirs]) => `${name} <- ${dirs.join(", ")}`)
      .join("; ")} (${dupes.length} group(s))`,
  );

if (errors.length) {
  for (const e of errors) process.stderr.write(`check-skill-routes: ${e}\n`);
  process.exit(1);
}
process.stdout.write(`skill-routes ok ${skills.length} skills\n`);
