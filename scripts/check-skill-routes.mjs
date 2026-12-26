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

const MENTION_RE = /`\/skill:([a-z0-9][a-z0-9-]*)`/g;
const USER_ONLY_MARKER_RE = /^[ \t]*\(user only(?=[),;]|$)/;
const ROUTER_DIR = "plugins/dstack-core/skills/dstack-guide";
const GUIDE_SELF_SLUG = "dstack-guide";
export function danglingMentions(files, slugs) {
  const out = [];
  for (const [path, text] of files) {
    for (const m of text.matchAll(MENTION_RE)) {
      if (!slugs.has(m[1])) out.push([path, m[1]]);
    }
  }
  return out;
}

export function extractGuideMentions(files) {
  const mentions = [];
  for (const [path, text] of files) {
    const lines = text.split(/\r?\n/);
    for (let i = 0; i < lines.length; i++) {
      const lineText = lines[i];
      for (const m of lineText.matchAll(MENTION_RE)) {
        const slug = m[1];
        const after = lineText.slice(m.index + m[0].length);
        mentions.push({
          path,
          line: i + 1,
          slug,
          hasUserOnlyMarker: USER_ONLY_MARKER_RE.test(after),
        });
      }
    }
  }
  return mentions;
}

export function auditGuideCoverage(files, inventory, { selfSlug = GUIDE_SELF_SLUG } = {}) {
  const mentions = extractGuideMentions(files);
  const mentionedSlugs = new Set();
  const unknownMentions = [];
  const markerMismatches = [];

  for (const mention of mentions) {
    const skill = inventory.get(mention.slug);
    if (!skill) {
      unknownMentions.push(mention);
      continue;
    }
    mentionedSlugs.add(mention.slug);
    if (mention.slug === selfSlug) continue;
    if (skill.humanOnly && !mention.hasUserOnlyMarker) {
      markerMismatches.push({
        ...mention,
        kind: "missing",
        expected: true,
        actual: false,
        dir: skill.dir,
      });
    } else if (!skill.humanOnly && mention.hasUserOnlyMarker) {
      markerMismatches.push({
        ...mention,
        kind: "spurious",
        expected: false,
        actual: true,
        dir: skill.dir,
      });
    }
  }

  const missingFromGuide = [];
  for (const [slug, skill] of inventory) {
    if (slug === selfSlug) continue;
    if (!mentionedSlugs.has(slug)) {
      missingFromGuide.push({ slug, dir: skill.dir });
    }
  }

  return { mentions, unknownMentions, markerMismatches, missingFromGuide };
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
  const entries = [];
  for (const [key, value] of Object.entries(raw)) {
    let decoded;
    try {
      decoded = parseScalar(value);
    } catch {
      return null;
    }
    entries.push({
      path: key,
      key,
      value: decoded,
      quote: value.startsWith("'") ? "'" : value.startsWith('"') ? '"' : null,
      raw: value,
    });
  }
  const setting = entries.find((entry) => entry.path === "disable-model-invocation");
  let humanOnly = false;
  if (setting) {
    try {
      humanOnly = parseExplicitBoolean(setting.raw);
    } catch (e) {
      if (e instanceof Error && e.message.startsWith("invalid boolean ")) return null;
      throw e;
    }
  }
  return { entries, humanOnly };
}

if (process.argv.includes("--self-test")) {
  const slugs = new Set(["ui-design", "from-moat-perspective", "from-skeptic-perspective"]);
  const planted = new Map([
    ["p/skills/a", "Use when x. Not for picking: use ui-design."],
    ["p/skills/b", "Use when y. Not for a seat take: use from-*-perspective seats."],
    ["p/skills/c", "Use when z (use ui-design). Not for running it: use the mewt CLI."],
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
  const mentions = danglingMentions(
    new Map([["p/router.md", "Run `/skill:ui-design`, then `/skill:no-such-skill` and `/skill:no-such-skill`."]]),
    slugs,
  );
  const wantMentions = [
    '["p/router.md","no-such-skill"]',
    '["p/router.md","no-such-skill"]',
  ];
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
  const escText = (raw) => `---\nname: x\ndescription: ${raw}\n---\n`;
  const escDesc = (raw) => routeFrontmatter(escText(raw))?.entries.find((e) => e.path === "description")?.value;
  const escapesOk =
    escDesc('"\\u0041"') === "A" &&
    escDesc('"\\\\n"') === "\\n" &&
    escDesc('"\\"quoted\\""') === '"quoted"' &&
    escDesc("'it''s'") === "it's" &&
    routeFrontmatter('---\r\nname: x\r\ndescription: "\\u0041"\r\n---\r\n')?.entries.find((e) => e.path === "description")?.value === "A" &&
    routeFrontmatter(escText('"\\x41"')) === null &&
    routeFrontmatter(escText('"\\ud800"')) === null;
  if (!sameCanonical(pointers, wantPointers) || !sameCanonical(mentions, wantMentions) || !policiesOk || !contradictionOk || !emptyHeaderOk || !brokenQuoteOk || !escapesOk) {
    process.stderr.write(
      `check-skill-routes self-test: dangling pointers ${JSON.stringify(pointers)}, dangling mentions ${JSON.stringify(mentions)} policy=${policiesOk} contradiction=${contradictionOk} emptyHeader=${emptyHeaderOk} brokenQuote=${brokenQuoteOk} escapes=${escapesOk}\n`,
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

const inventory = new Map();
const duplicateSkills = [];
for (const [slug, dir] of skills) {
  if (inventory.has(slug)) {
    duplicateSkills.push(`${slug}: ${inventory.get(slug).dir} and ${dir}`);
    continue;
  }
  inventory.set(slug, {
    slug,
    dir,
    humanOnly: parsed.get(dir)?.humanOnly ?? false,
  });
}
if (duplicateSkills.length)
  errors.push(
    `duplicate skill owner: ${duplicateSkills.slice(0, 5).join("; ")} (${duplicateSkills.length} total)`,
  );

const routerReferences = readdirSync(join(ROOT, ROUTER_DIR, "references"))
  .filter((f) => f.endsWith(".md"))
  .map((f) => `references/${f}`);
const routerFiles = new Map(
  ["SKILL.md", ...routerReferences].map((rel) => [
    `${ROUTER_DIR}/${rel}`,
    readFileSync(join(ROOT, ROUTER_DIR, rel), "utf8"),
  ]),
);
const guideAudit = auditGuideCoverage(routerFiles, inventory);
const danglingRouter = guideAudit.unknownMentions.map(
  (m) => `${m.path}:${m.line}: /skill:${m.slug} names no skill`,
);
if (danglingRouter.length)
  errors.push(`${danglingRouter.slice(0, 5).join("; ")} (${danglingRouter.length} total)`);
const missingGuide = guideAudit.missingFromGuide.map(
  (s) => `${s.dir}/SKILL.md: missing guide route for /skill:${s.slug}`,
);
if (missingGuide.length)
  errors.push(`missing guide coverage: ${missingGuide.slice(0, 5).join("; ")} (${missingGuide.length} total)`);
const markerErrors = guideAudit.markerMismatches.map((m) =>
  m.kind === "missing"
    ? `${m.path}:${m.line}: /skill:${m.slug} is user-only but missing (user only) marker`
    : `${m.path}:${m.line}: /skill:${m.slug} has spurious (user only) marker`,
);
if (markerErrors.length)
  errors.push(`user-only marker mismatches: ${markerErrors.slice(0, 5).join("; ")} (${markerErrors.length} total)`);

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
