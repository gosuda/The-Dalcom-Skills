#!/usr/bin/env node
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  lstatSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, relative } from "node:path";
import { ROOT, loadCatalog, skillRows } from "./plugin-surfaces.mjs";

const REGISTERED = [
  ...[
    "audit-project",
    "autopilot",
    "autoplan",
    "autowatch",
    "brainstorm",
    "docs-practices",
    "doubt-driven",
    "exhaustive-coverage",
    "from-first-principles",
    "grill-core",
    "ideate-multiple-agents",
    "fan-out",
    "parallel-reviews",
    "plans-review",
    "plans",
    "plans-complete",
    "plans-thorough",
    "resolve",
    "resolve-pr-comments",
    "review-fix-loop",
    "reviews",
    "security-review",
    "skill-scanner",
    "spec-driven",
    "subagent-driven",
    "tests-purge-unneeded",
  ].map((slug) => `dstack-core/${slug}`),
  ...[
    "bakeoff",
    "council",
    "cross-critique",
    "decision-rationale-gaps",
    "design-gate-brainstorming",
    "prism",
  ].map((slug) => `dstack-planning/${slug}`),
  ...[
    "cybernetic-loop",
    "diamond-task",
    "guardrail-carve-run",
    "implement-spec",
    "partition-scopes-to-subagents",
  ].map((slug) => `dstack-run/${slug}`),
  ...[
    "c-security-review",
    "function-audit-context-analyzer",
    "security-finding-verification",
    "smart-contract-secure-workflow",
    "triage-security-finding",
  ].map((slug) => `dstack-security/${slug}`),
  ...[
    "accessibility-engineering",
    "fixed-view-visual-benchmark",
    "frontend-fidelity-rebuild",
    "thumbnail-accuracy-scorecard",
  ].map((slug) => `dstack-design/${slug}`),
  ...[
    "automaintain",
    "gate-and-merge",
    "modernize",
    "watch-and-repair-pr",
  ].map((slug) => `dstack-git/${slug}`),
  ...[
    "dedup-skills",
    "model-challenge",
    "model-retuning",
    "review-plugin-submission",
  ].map((slug) => `dstack-skills/${slug}`),
  ...[
    "benchmark-checklist",
    "optimize-extremely",
  ].map((slug) => `dstack-performance/${slug}`),
  ...[
    "deep-research",
    "drift-detect",
  ].map((slug) => `dstack-research/${slug}`),
  ...[
    "interrogate",
    "perspective-complete-review",
  ].map((slug) => `dstack-review/${slug}`),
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
function loadVendoredFiles(root) {
  const canonicalDirectory = join(
    root,
    "plugins/dstack-planning/skills/let-fate-decide",
  );
  if (!existsSync(canonicalDirectory)) return new Set();
  const result = spawnSync(
    "python3",
    [
      "-c",
      "import json, runpy; print(json.dumps(sorted(runpy.run_path('scripts/check-voice.py')['VENDORED_UPSTREAM'])))",
    ],
    { cwd: root, encoding: "utf8", timeout: 5000 },
  );
  if (result.error) {
    throw new Error(`vendor inventory unavailable: ${result.error.message}`);
  }
  if (result.status !== 0) {
    throw new Error(`vendor inventory unavailable: ${result.stderr}`);
  }
  let paths;
  try {
    paths = JSON.parse(result.stdout);
  } catch (error) {
    throw new Error(`vendor inventory is not valid JSON: ${error.message}`);
  }
  if (
    !Array.isArray(paths) ||
    paths.some((path) => typeof path !== "string")
  ) {
    throw new Error("vendor inventory is not a string array");
  }
  return new Set(paths);
}
const NEW_WORKER = /\b(?:new|separate)\s+read-only\s+(?:reviewer|worker|subagent|critic|judge|assessor|evaluator)\b/;
// A work-unit noun is the head only when no unit noun follows it. In
// `<unit> pass` the first noun is a modifier naming the workflow and
// `pass` is the head, so the phrase runs a named workflow instead of
// assigning an actor.
function workUnitHead(nouns) {
  return `(?:${nouns})\\b(?!\\s+(?:reviews?|passes|pass|assessments?)\\b)`;
}
const INDEPENDENT_ROLE = new RegExp(
  `\\b(?:independent|separate)(?:\\s+read-only)?\\s+(?:(?:reviewers?|judges?|evaluators?|critics?|assessors?)\\b|${workUnitHead("reviews?|passes|pass")})`,
);
const INDEPENDENT_ASSIGNMENT = new RegExp(
  `\\b(?:ask|start|dispatch|assign|spawn|use|run|launch|request)\\s+(?:(?:one|each|another|a|an|the)\\s+)?(?:independent|separate)(?:\\s+read-only)?\\s+(?:(?:reviewers?|judges?|critics?|assessors?|evaluators?)\\b|${workUnitHead("reviews?|passes|pass")})`,
);
const ALL_PASSES = /\b(?:each|every|all)\s+independent\s+(?:reviews?|passes|pass|assessments?)\b/;
const SECOND_ASSIGNMENT = /\b(?:second|another|next|additional)\s+independent\s+(?:passes|pass|reviewers?|reviews?|assessments?)\b/;
const REVIEW_HEADING =
  /^#{1,6}\s+(?:(?:independent|separate|read-only)\s+)?(?:review|reviewer|assessment|evaluator|judge|critic)(?:\s+(?:handoff|pass))?\s*$/;
const HANDOFF_HEADING =
  /^#{1,6}\s+(?:reviewer\s+)?(?:inputs?|scope|rubric|criteria|outputs?|result|failure|retry|report|handoff|procedure)\b/;
const NOT_RUN_OUTCOME =
  /\b(?:record|report|mark|return|set|writ|emit)\w*\b[^.;\n]*?\bnot(?:\s+|-)run\b|\b(?:status|outcome|verdict)\b[^.;\n]{0,30}?\bnot(?:\s+|-)run\b/;
const SELF_REVIEW_FALLBACK =
  /\bfall(?:ing)?(?:\s+back|back)s?\b[^.;\n]*?\bself-review\b|\bself-review\b[^.;\n]*?\b(?<!not\s)(?<!never\s)(?:permitted|allowed|acceptable)\b|\b(?<!not\s)(?<!never\s)(?:permitted|allowed|acceptable)\b[^.;\n]*?\bfall(?:ing)?(?:\s+back|back)s?\b[^.;\n]*?\bself-review\b|\b(?:proceed on|rely on|allow|accept|count|use|substitute|perform|run|prefer|do|request)\s+(?:an?\s+)?(?:self-review|self-questioning)\b|\b(?:review|judge) your own work\b/;
const NO_SELF_REVIEW = [
  /never self-review/,
  /no same-context substitution/,
  /never substitute self-review/,
  /do not review your own work/,
  /never review your own work/,
  /no self-review/,
  /do not use self-review/,
  /no same-context review/,
  /not allowed to self-review/,
];
const PROHIBITION = new RegExp(
  `\\b(?:${[
    "never",
    "do not",
    "don't",
    "cannot",
    "can't",
    "must not",
    "forbid",
    "forbidden",
    "refuse",
    "decline",
    "prohibit",
    "prohibited",
    "not for",
    "no same-context substitution",
    "not allowed",
    "no self-review",
    "no same-context review",
  ].join("|")})\\b`,
);
const REVIEW_SUBJECTS = new Set(["audit","audits","reviewer","reviewers","worker","workers","review","reviews","judge","judges","evaluator","evaluators","critic","critics","assessor","assessors","assessment","assessments","response","responses","pass","passes","subagent","subagents"]);
const NON_REVIEWER_SUBJECTS = new Set(["dependency","dependencies","test","tests","check","checks","build","builds","formatter","server","network","optional","suite","suites","job","jobs","command","commands"]);
const NEGATION_TOKEN = /[.!?;\n]+|,|\bbut\b|\bif\b|\bwhenever\b|\bwhen\b|\bunless\b|\band\b(?=\s+(?:run|perform|review|use|reuse|resume|proceed|treat|count|mark|report|judge|evaluate|retry|start|give|send|strip|exclude|omit)\b)|\b(?:never|do not|don't|must not|cannot|can't|should not|shall not|not allowed|not for|forbid\w*|prohibit\w*|refus\w*|no self-review|no same-context substitution|no same-context review)\b|\bnot\b/g;
const PASSIVE_WORDS = new Set(["is", "are", "was", "were", "be", "been", "being", "must", "should", "shall", "can", "cannot", "can't", "will", "would", "may", "might"]);

function stripInlineMarkup(text) {
  const stripEmphasis = (value) => {
    let previous;
    let result = value;
    do {
      previous = result;
      result = result
        .replace(/\*\*([^*]+)\*\*/g, "$1")
        .replace(/__([^_]+)__/g, "$1")
        .replace(/\*([^*]+)\*/g, "$1")
        .replace(/_([^_]+)_/g, "$1");
    } while (result !== previous);
    return result;
  };
  let result = "";
  let index = 0;
  while (index < text.length) {
    const start = text.indexOf("`", index);
    if (start === -1) {
      result += stripEmphasis(text.slice(index));
      break;
    }
    result += stripEmphasis(text.slice(index, start));
    let delimiterEnd = start + 1;
    while (text[delimiterEnd] === "`") delimiterEnd += 1;
    const delimiter = text.slice(start, delimiterEnd);
    const end = text.indexOf(delimiter, delimiterEnd);
    if (end === -1) {
      index = delimiterEnd;
      continue;
    }
    result += text.slice(delimiterEnd, end);
    index = end + delimiter.length;
  }
  return result;
}

function normalize(text) {
  return stripInlineMarkup(text)
    .toLowerCase()
    .replace(/[“”]/g, '"')
    .replace(/[‘’]/g, "'")
    .replace(/[‐‑‒–—―]/g, "-")
    .replace(/\s+/g, " ")
    .trim();
}

function hasAffirmativeMatch(text, pattern) {
  return affirmativeMatchIndexes(text, pattern).length > 0;
}

function affirmativeMatchIndexes(text, pattern) {
  const indexes = [];
  const flags = pattern.flags.includes("g") ? pattern.flags : `${pattern.flags}g`;
  let scanPos = 0;
  let strong = false;
  let wordsSinceNot = Infinity;
  const countWords = (value) => {
    if (!Number.isFinite(wordsSinceNot) || !value) return;
    wordsSinceNot += value.match(/[a-z0-9'-]+/g)?.length ?? 0;
  };
  const isBoundary = (value) =>
    value === "," || value === "and" || value === "but" || value === "if" ||
    value === "when" || value === "whenever" || value === "unless" ||
    /^[.!?;\n]+$/.test(value);
  for (const match of text.matchAll(new RegExp(pattern.source, flags))) {
    const segmentEnd = match.index;
    if (segmentEnd > scanPos) {
      const segmentLength = segmentEnd - scanPos;
      const haystack = text.slice(scanPos, Math.min(text.length, segmentEnd + 40));
      let position = 0;
      for (const token of haystack.matchAll(NEGATION_TOKEN)) {
        if (token.index >= segmentLength) break;
        countWords(haystack.slice(position, token.index));
        if (isBoundary(token[0])) {
          strong = false;
          wordsSinceNot = Infinity;
        } else if (token[0] === "not") {
          wordsSinceNot = 0;
        } else {
          strong = true;
        }
        position = token.index + token[0].length;
      }
      countWords(haystack.slice(position, segmentLength));
    }
    let negated = strong || wordsSinceNot <= 4;
    if (!negated && /^not\b/.test(match[0])) {
      const tail = text.slice(Math.max(0, match.index - 40), match.index);
      const lastWord = tail.match(/([a-z0-9'-]+)\s*$/)?.[1];
      if (["do", "must", "should", "shall", "can"].includes(lastWord)) negated = true;
    }
    if (!negated) indexes.push(match.index);
    scanPos = match.index + match[0].length;
  }
  return indexes;
}

function hasLimitedInputs(text) {
  const first = new Set(["artifact", "brief"]);
  const second = new Set(["rubric", "criteria"]);
  const third = new Set(["source", "sources", "path", "paths"]);
  const skip = new Set(["the", "a", "an", "neutral"]);
  const clauseVerbs = new Set(["give", "gives", "giving", "given", "pass", "passes", "passing", "passed", "send", "sends", "sending", "sent", "provide", "provides", "providing", "provided", "see", "sees", "seeing", "seen"]);
  const isNegation = (word) => word === "not" || word === "never" || word === "cannot" || word === "can't" || word === "don't" || /^forbid\w*$/.test(word) || /^prohibit\w*$/.test(word) || /^refus\w*$/.test(word);
  const negatedBefore = (words, commaBefore, index) => {
    for (let i = index - 1; i >= Math.max(0, index - 8); i -= 1) {
      const word = words[i];
      if (clauseVerbs.has(word)) {
        for (let j = i - 1; j >= Math.max(0, i - 2); j -= 1) {
          const prior = words[j];
          if (prior === "but" || prior === "and") break;
          if (isNegation(prior)) return true;
          if (commaBefore[j]) break;
        }
        return false;
      }
      if (word === "but" || word === "and") return false;
      if (isNegation(word)) return true;
      if (commaBefore[i]) return false;
    }
    return false;
  };
  const hasPrefix = (words, commaBefore, index) => {
    let i = index - 1;
    while (i >= 0 && skip.has(words[i])) i -= 1;
    if (words[i] === "only") return !negatedBefore(words, commaBefore, i);
    if (words[i] === "to" && words[i - 1] === "limited") return true;
    for (let j = index - 1; j >= Math.max(0, index - 10); j -= 1) {
      const word = words[j];
      if (word === "only") return !negatedBefore(words, commaBefore, j);
      if (word === "plus" || word === "but" || isNegation(word)) return false;
    }
    return false;
  };
  for (const clause of text.split(/[.;!?\n]+/)) {
    const wordMatches = [...clause.matchAll(/[a-z0-9][a-z0-9'-]*/g)]; const words = wordMatches.map((match) => match[0]); const commaBefore = wordMatches.map((match, wordIndex) => wordIndex > 0 && clause.slice(wordMatches[wordIndex - 1].index + wordMatches[wordIndex - 1][0].length, match.index).includes(","));
    let stage = 0;
    let prefix = false;
    for (let index = 0; index < words.length; index += 1) {
      const word = words[index];
      if (stage === 0) {
        if (first.has(word) && !negatedBefore(words, commaBefore, index)) { stage = 1; prefix = hasPrefix(words, commaBefore, index); }
      } else if (stage === 1) {
        if (word === "plus") stage = 0;
        else if (second.has(word)) stage = 2;
      } else if (stage === 2) {
        if (word === "plus") stage = 0;
        else if (third.has(word)) {
          if (prefix) {
            let nextIndex = index + 1;
            while (words[nextIndex] === "paths" || words[nextIndex] === "path" || words[nextIndex] === "list") nextIndex += 1;
            if (words[nextIndex] !== "plus") return true;
            stage = 0;
          } else stage = 3;
        }
      } else if (word === "only") {
        return true;
      } else if (word !== "paths" && word !== "path" && word !== "list") {
        stage = 0;
        if (first.has(word) && !negatedBefore(words, commaBefore, index)) { stage = 1; prefix = hasPrefix(words, commaBefore, index); }
      }
    }
  }
  return false;
}

function frontmatterBounds(text) {
  const opening = /^---[ \t]*(?:\r\n|\r|\n)/.exec(text);
  if (!opening) return null;
  const closing = /(?:^|\n|\r)---[ \t]*(?:\r\n|\r|\n|$)/g;
  closing.lastIndex = Math.max(0, opening[0].length - 1);
  const match = closing.exec(text);
  if (!match) return null;
  const end = match.index + match[0].length;
  return { end, lines: text.slice(0, end).split(/\r\n|\r|\n/).length - 1 };
}

function bodyWithoutFrontmatter(text) {
  const bounds = frontmatterBounds(text);
  return bounds ? text.slice(bounds.end) : text;
}

function frontmatterLineOffset(text) {
  const bounds = frontmatterBounds(text);
  return bounds ? bounds.lines : 0;
}

function proseLines(text) {
  const body = bodyWithoutFrontmatter(text);
  const offset = body ? frontmatterLineOffset(text) : 0;
  const lines = [];
  let fence = null;
  for (const [index, original] of body.split(/\r\n|\r|\n/).entries()) {
    const marker = /^\s*(`{3,}|~{3,})/.exec(original)?.[1];
    if (fence) {
      if (marker && marker[0] === fence[0] && marker.length >= fence.length && !original.trimStart().slice(marker.length).trim()) {
        fence = null;
        lines.push({ number: offset + index + 1, text: "" });
      }
      continue;
    }
    if (marker) {
      fence = marker;
      lines.push({ number: offset + index + 1, text: "" });
      continue;
    }
    lines.push({ number: offset + index + 1, text: normalize(original) });
  }
  return lines;
}

function paragraphs(lines) {
  const result = [];
  let current = null;
  for (const line of lines) {
    const text = line.text.trim();
    if (!text) {
      current = null;
      continue;
    }
    const isHeading = /^#{1,6}\s/.test(text);
    const isListItem = /^(?:[-*+]|\d+[.)])\s/.test(text);
    if (!current || isHeading || isListItem) {
      current = {
        number: line.number,
        text,
        spans: [{ number: line.number, start: 0, end: text.length }],
      };
      result.push(current);
      if (isHeading) current = null;
    } else {
      const start = current.text.length + 1;
      current.text = `${current.text} ${text}`;
      current.spans.push({ number: line.number, start, end: current.text.length });
    }
  }
  return result;
}

function lineAtOffset(block, offset) {
  if (!block.spans?.length) return block.number;
  let low = 0;
  let high = block.spans.length - 1;
  let answer = high;
  while (low <= high) {
    const middle = (low + high) >> 1;
    if (offset < block.spans[middle].end) {
      answer = middle;
      high = middle - 1;
    } else {
      low = middle + 1;
    }
  }
  return block.spans[answer].number;
}

function splitBlockSentences(block) {
  const out = [];
  let start = 0;
  for (let index = 0; index < block.text.length; index += 1) {
    if (!".!?".includes(block.text[index])) continue;
    if (block.text[index] === "." && /^\s*\d+$/.test(block.text.slice(start, index))) continue;
    let end = index + 1;
    while (end < block.text.length && ".!?".includes(block.text[end])) end += 1;
    const raw = block.text.slice(start, end);
    const lead = raw.length - raw.trimStart().length;
    const text = raw.trim();
    if (text) out.push({ number: lineAtOffset(block, start + lead), text });
    start = end;
    index = end - 1;
  }
  const tail = block.text.slice(start);
  const tailLead = tail.length - tail.trimStart().length;
  const tailText = tail.trim();
  if (tailText) out.push({ number: lineAtOffset(block, start + tailLead), text: tailText });
  return out;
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
  return section.lines.map((line) => line.text).join(" ");
}

function reviewGroups(file) {
  const groups = [];
  let current = null;
  for (const section of sections(file)) {
    const text = sectionText(section);
    const hasNewWorker = hasAffirmativeMatch(text, NEW_WORKER);
    const hasIndependentRole = paragraphs(section.lines).some(({ text: prose }) =>
      hasAffirmativeMatch(prose, INDEPENDENT_ASSIGNMENT));
    if (current && HANDOFF_HEADING.test(section.heading)) {
      current.sections.push(section);
    } else if (REVIEW_HEADING.test(section.heading) || hasNewWorker || hasIndependentRole) {
      current = { file, sections: [section] };
      groups.push(current);
    } else if (section.heading) {
      current = null;
    }
  }
  for (const group of [...groups]) {
    const text = group.sections.map((section) => sectionText(section)).join("\n");
    if (hasAffirmativeMatch(text, ALL_PASSES)) continue;
    const sentences = group.sections
      .flatMap((section) =>
        paragraphs(section.lines).flatMap((block) => splitBlockSentences(block)),
      )
      .filter((sentence) => !/^#{1,6}\s/.test(sentence.text));
    const units = [];
    for (const sentence of sentences) {
      const offsets = affirmativeMatchIndexes(sentence.text, SECOND_ASSIGNMENT);
      if (!offsets.length) {
        units.push({ number: sentence.number, text: sentence.text, startsChunk: false });
        continue;
      }
      const segments = [];
      for (const offset of offsets) {
        const semicolon = offset === 0 ? -1 : sentence.text.lastIndexOf(";", offset - 1);
        const segmentStart = semicolon + 1;
        const leadIn = new Set(["a", "an", "the", "run", "start", "please", "then", "for", "and"]);
        const prefixWords = (sentence.text.slice(segmentStart, offset).match(/[a-z]+/gi) ?? []).map((word) => word.toLowerCase());
        let clauseStart;
        if (prefixWords.every((word) => leadIn.has(word))) {
          clauseStart = segmentStart;
          while (clauseStart < offset && sentence.text[clauseStart] === " ") clauseStart += 1;
        } else {
          clauseStart = offset;
          const before = sentence.text.slice(segmentStart, offset);
          const words = [...before.matchAll(/[a-z]+/gi)];
          for (let index = words.length - 1; index >= 0; index -= 1) {
            if (!leadIn.has(words[index][0].toLowerCase())) break;
            clauseStart = segmentStart + words[index].index;
          }
        }
        let start = clauseStart;
        if (segments.some((segment) => segment.start === start)) start = offset;
        while (start > segmentStart && /[a-z0-9'-]/.test(sentence.text[start - 1])) start -= 1;
        if (!segments.some((segment) => segment.start === start)) segments.push({ start, startsChunk: true });
      }
      segments.sort((a, b) => a.start - b.start);
      if (!segments.some((segment) => segment.start === 0)) segments.unshift({ start: 0, startsChunk: false });
      for (let index = 0; index < segments.length; index += 1) {
        const end = segments[index + 1]?.start ?? sentence.text.length;
        const text = sentence.text.slice(segments[index].start, end).trim();
        if (text) units.push({ number: sentence.number, text, startsChunk: segments[index].startsChunk });
      }
    }
    if (!units.some((unit) => unit.startsChunk)) continue;
    const groupIndex = groups.indexOf(group);
    if (groupIndex === -1) continue;
    const chunks = [];
    let currentChunk = null;
    for (const unit of units) {
      if (unit.startsChunk || !currentChunk) {
        currentChunk = { file, sections: [{ heading: "", lines: [] }] };
        chunks.push(currentChunk);
      }
      currentChunk.sections[0].lines.push({ number: unit.number, text: unit.text });
    }
    groups.splice(groupIndex, 1, ...chunks.filter((chunk) => chunk.sections[0].lines.length));
  }
  return groups;
}

const CLAUSE_SPLIT =
  /[;.!?]+|,(?=\s+(?:then\s+)?(?:run|perform|review|use|reuse|resume|proceed|treat|count|mark|report|record|return|send|publish|post|start|include|provide|give|strip|exclude|omit|fall back)\b)|\bbut\b|\bif\b|\band\b(?=\s+(?:run|perform|review|use|reuse|resume|proceed|treat|count|mark|report|judge|evaluate|decline|start|give|send|strip|exclude|omit)\b)/g;

function splitClauses(block) {
  const out = [];
  let pos = 0;
  for (const match of block.text.matchAll(CLAUSE_SPLIT)) {
    const raw = block.text.slice(pos, match.index);
    const lead = raw.length - raw.trimStart().length;
    const text = raw.trim();
    if (text) out.push({ number: lineAtOffset(block, pos + lead), text });
    pos = match.index + match[0].length;
  }
  const tail = block.text.slice(pos);
  const tailLead = tail.length - tail.trimStart().length;
  const tailText = tail.trim();
  if (tailText) out.push({ number: lineAtOffset(block, pos + tailLead), text: tailText });
  return out;
}

function proseParagraphs(text) {
  return paragraphs(proseLines(text));
}

function clauses(file) {
  return proseParagraphs(file.text).flatMap((block) => splitClauses(block));
}

function handoffClauses(group) {
  return group.sections.flatMap((section) =>
    paragraphs(section.lines).flatMap((block) => splitClauses(block)),
  );
}

function isProhibited(text) {
  return PROHIBITION.test(text);
}

function hasFindingMatch(text, pattern, firstProhibition) {
  const flags = pattern.flags.includes("g") ? pattern.flags : `${pattern.flags}g`;
  for (const match of text.matchAll(new RegExp(pattern.source, flags))) {
    if (firstProhibition !== -1 && firstProhibition <= match.index) continue;
    if (firstProhibition > match.index) {
      const between = text.slice(match.index + match[0].length, firstProhibition);
      const words = between.trim().split(/\s+/).filter(Boolean);
      if (words.length <= 2 && words.every((word) => PASSIVE_WORDS.has(word))) continue;
    }
    return true;
  }
  return false;
}

function hasNotRunOnFailure(text) {
  for (const sentence of text.split(/[.!?]+/)) {
    const boundary = /\b(?:and|but|then)\b(?=\s+(?:(?:do not|must not|should not|never|cannot|don't)\s+)?(?:record|report|mark|return|set|write|emit)\b)/g;
    for (const clause of sentence.split(";")) {
      const instructions = clause.split(boundary);
      const sharedCondition = instructions[0].match(/^\s*(?:if|when|whenever)\b([^,]+),/)?.[1];
      for (const [position, instruction] of instructions.entries()) {
        for (const index of affirmativeMatchIndexes(instruction, NOT_RUN_OUTCOME)) {
          const outcome = instruction.slice(index).match(NOT_RUN_OUTCOME)[0];
          const assignment = outcome.split(/\bas\s+[^,]*?(?:,|\b(?:and|but|then)\b)\s*/).at(-1);
          const subject = assignment.split(/\b(?:of|in|on|for|from|during|within|by|under|with|as|after|before)\b/)
            .map(phrase => {
              const words = phrase.match(/[a-z0-9'-]+/g) ?? [];
              if (words.includes("optional")) return "optional";
              return words.findLast(isFailureSubject);
            })
            .find(Boolean);
          if (subject && !REVIEW_SUBJECTS.has(subject)) continue;
          const tail = instruction.slice(index + outcome.length);
          const condition = tail.match(/^\s+(?:only\s+)?(?:if|when|whenever)\b([^;]*)/);
          const prefix = instruction.slice(0, index);
          const preceding = prefix.match(/\b(?:if|when|whenever)\b([^,;]+),?\s*$/);
          const trigger = condition?.[1] ?? preceding?.[1] ?? (position > 0 ? sharedCondition : undefined) ?? sentence;
          if (/\bbefore (?:the )?(?:retry|second attempt)\b/.test(trigger)) continue;
          if (/\b(?:first|initial|1st) (?:attempt|pass|try|run|review)\b/.test(trigger)) {
            const clauses = trigger.split(/[,;]|\b(?:after|then|but|while|because)\b/);
            const coversRetry = clauses.some(clause =>
              /\b(?:retry|second attempt)\b/.test(clause) && hasReviewFailure(clause)
            );
            if (coversRetry) return true;
            continue;
          }
          if (hasReviewFailure(trigger)) return true;
        }
      }
    }
  }
  return false;
}

function isFailureSubject(word) {
  return REVIEW_SUBJECTS.has(word) || NON_REVIEWER_SUBJECTS.has(word) || word.startsWith("lint");
}

function hasReviewFailure(text) {
  if (/\bno (?:reviewer|worker|subagent) (?:is available|can start|could deliver)\b/.test(text)) return true;
  for (const segment of text.split(/[,;\n]+/)) {
    const words = segment.match(/[a-z0-9][a-z0-9'-]*/g) ?? [];
    let subject = null;
    for (let index = 0; index < words.length; index += 1) {
      const word = words[index];
      const next = words[index + 1];
      let priorIndex = index - 1;
      while (priorIndex >= 0 && ["ever", "under", "any", "circumstances"].includes(words[priorIndex])) priorIndex -= 1;
      const prior = words[priorIndex];
      const negated = ["not", "never", "cannot", "can't", "no"].includes(prior) || prior?.endsWith("n't");
      const failure = !negated && (
        /^fail(?:s|ed|ing|ure)?$/.test(word) ||
        ["unavailable", "missing", "unable", "absent"].includes(word) ||
        (word === "cannot" && !/^fail(?:s|ed|ing|ure)?$/.test(next ?? "")) ||
        (/^time[ds]?$/.test(word) && next === "out") ||
        (/^return(?:s|ed)?$/.test(word) && next === "empty" &&
          (!words[index + 2] || ["response", "output", "reply", "or", "and", "after", "before", "during", "on", "at"].includes(words[index + 2]))) ||
        (word === "no" && next?.startsWith("response"))
      );
      if (failure) {
        if (subject === "other") continue;
        if (subject === "review") return true;
        if (next && REVIEW_SUBJECTS.has(next)) return true;
        if (next && (NON_REVIEWER_SUBJECTS.has(next) || next.startsWith("lint"))) continue;
        return true;
      }
      if (subject === "other" && /^audits?$/.test(word)) continue;
      if (isFailureSubject(word)) subject = REVIEW_SUBJECTS.has(word) ? "review" : "other";
    }
  }
  return false;
}

function errorFor(root, file, line, rule, detail) {
  return { path: relative(root, file.path), line, rule, detail };
}

function readMarkdownFiles(root, key, vendorFiles) {
  const [plugin, slug] = key.split("/");
  const directory = join(root, "plugins", plugin, "skills", slug);
  const skillPath = join(directory, "SKILL.md");
  if (!existsSync(skillPath)) throw new Error(`${key}: missing SKILL.md`);
  const skillStat = lstatSync(skillPath);
  if (skillStat.isSymbolicLink() || !skillStat.isFile()) {
    const error = new Error(`${key}: SKILL.md is a symlink or not a regular file`);
    error.path = skillPath;
    throw error;
  }
  const paths = [skillPath];
  const references = join(directory, "references");
  const walk = (current) => {
    let currentStat;
    try {
      currentStat = lstatSync(current);
    } catch (error) {
      if (error.code === "ENOENT") return;
      throw error;
    }
    if (currentStat.isSymbolicLink()) {
      const error = new Error(`${key}: symlink in references: ${relative(root, current)}`);
      error.path = current;
      throw error;
    }
    for (const entry of readdirSync(current, { withFileTypes: true })) {
      const path = join(current, entry.name);
      const stat = lstatSync(path);
      if (stat.isSymbolicLink()) {
        const error = new Error(`${key}: symlink in references: ${relative(root, path)}`);
        error.path = path;
        throw error;
      }
      if (stat.isDirectory()) walk(path);
      else if (stat.isFile() && entry.name.endsWith(".md")) paths.push(path);
    }
  };
  walk(references);
  if (key === "dstack-testing/tests-advanced") {
    for (const name of EVALUATOR_REFERENCES) {
      const path = join(references, name);
      if (!existsSync(path) || !lstatSync(path).isFile()) {
        const error = new Error(`${key}: missing required reference ${name}`);
        error.path = path;
        throw error;
      }
    }
  }
  return paths
    .filter((path) => !vendorFiles.has(relative(root, path)))
    .map((path) => ({ path, text: readFileSync(path, "utf8") }));
}

function checkRegistered(root, key, files) {
  const groups = files.flatMap((file) => reviewGroups(file));
  if (!groups.length) {
    const [plugin, slug] = key.split("/");
    const skillFile = {
      path: join(root, "plugins", plugin, "skills", slug, "SKILL.md"),
    };
    return [
      errorFor(root, skillFile, 1, "new-worker", `${key}: new-worker`),
    ];
  }
  const errors = [];
  for (const group of groups) {
    const text = group.sections.map((section) => sectionText(section)).join("\n");
    const at = (rule) =>
      errorFor(
        root,
        group.file,
        group.sections[0]?.lines[0]?.number || 1,
        rule,
        `${key}: ${rule}`,
      );
    const requiredChecks = [
      [
        hasAffirmativeMatch(text, NEW_WORKER),
        "new-worker",
      ],
      [
        hasLimitedInputs(text),
        "limited-inputs",
      ],
      [
        hasAffirmativeMatch(
          text,
          /\b(?:strip|exclude|omit|withhold)\s+(?:the\s+)?author(?:'s)?\s+(?:rationale|reasoning)|without author rationale/,
        ),
        "author-rationale",
      ],
      [
        hasAffirmativeMatch(text, /parent-turn\s*:\s*(?:unverified|verified)\b/),
        "parent-turn",
      ],
      [
        hasAffirmativeMatch(text, /host-instructions\s*:\s*(?:excluded\b|leaked\s*\([^)\n]*\S[^)\n]*\))/),
        "host-instructions",
      ],
      [
        hasAffirmativeMatch(text, /retry once|one retry|retry[^.\n;]*once/),
        "retry-once",
      ],
      [
        hasNotRunOnFailure(text),
        "not-run-on-failure",
      ],
      [
        NO_SELF_REVIEW.some((pattern) => pattern.test(text)),
        "no-self-review",
      ],
      [
        /never fork or resume|do not fork or reuse|never fork, resume|do not fork, resume|never reuse a reviewer|do not reuse a reviewer/.test(
          text,
        ),
        "no-context-reuse",
      ],
    ];
    errors.push(
      ...requiredChecks
        .filter(([condition, rule]) => !condition)
        .map(([, rule]) => at(rule)),
    );
  }
  return errors;
}

function hasSameContextReview(text) {
  const runVerbs = new Set(["run", "perform", "use", "accept", "do", "conduct", "complete", "produce", "carry"]);
  const displayVerbs = new Set(["display", "show", "present", "print", "report", "surface"]);
  const reviewNouns = new Set(["review", "reviews", "assessment", "assessments", "evaluation", "evaluations", "verdict", "verdicts"]);
  const tokens = [...text.matchAll(/[a-z0-9][a-z0-9'-]*/g)].map((match) => ({ word: match[0], index: match.index }));
  const firstProhibition = text.search(PROHIBITION);
  const prohibitedAt = (at) => firstProhibition !== -1 && firstProhibition <= at;
  const prohibitedAfter = (at) => {
    if (firstProhibition === -1 || firstProhibition <= at) return false;
    const words = text.slice(at, firstProhibition).trim().split(/\s+/).filter(Boolean);
    return words.length <= 3 && words.every((word) => PASSIVE_WORDS.has(word.replace(/[^a-z'-]/g, "")));
  };
  let governor = null;
  let governorIndex = -1;
  let governorPos = -1;
  for (let i = 0; i < tokens.length; i += 1) {
    const token = tokens[i];
    const prev = tokens[i - 1];
    const next = tokens[i + 1];
    if (token.word === "inline" && next && reviewNouns.has(next.word)) {
      if (governor === "run" && i - governorPos <= 4 && !prohibitedAt(governorIndex)) return true;
    } else if (reviewNouns.has(token.word) && next?.word === "inline") {
      if (governor === "run" && i - governorPos <= 4 && !prohibitedAt(governorIndex)) return true;
      if (!governor && i === 0 && !prohibitedAt(token.index) && !prohibitedAfter(next.index + next.word.length)) return true;
    }
    const sameContext =
      next?.word === "same-context" ||
      (next?.word === "same" && tokens[i + 2]?.word === "context") ||
      tokens[i + 2]?.word === "same-context" ||
      (tokens[i + 2]?.word === "same" && tokens[i + 3]?.word === "context") ||
      tokens[i + 3]?.word === "same-context" ||
      (tokens[i + 3]?.word === "same" && tokens[i + 4]?.word === "context") ||
      prev?.word === "same-context" ||
      (prev?.word === "context" && tokens[i - 2]?.word === "same");
    if (reviewNouns.has(token.word) && sameContext) {
      if (governor === "run" && i - governorPos <= 4 && !prohibitedAt(governorIndex)) return true;
      if (!governor && i === 0 && !prohibitedAt(token.index) && !prohibitedAfter(token.index + token.word.length)) return true;
    }
    if (runVerbs.has(token.word)) { governor = "run"; governorIndex = token.index; governorPos = i; }
    else if (displayVerbs.has(token.word)) { governor = "display"; governorIndex = token.index; governorPos = i; }
  }
  return false;
}

function isUnapprovedExternalSend(text) {
  const contrastAt = text.search(/\b(?:rather than|instead of)\b/);
  const directedText = contrastAt === -1 ? text : text.slice(0, contrastAt);
  const subject = /\bexternal\s+(?:sends?|assessments?|reviews?)\b/;
  const action = /\b(?:send\w*|submit\w*|dispatch\w*|start\w*|request\w*|run|perform\w*|publish\w*|post\w*|conduct\w*|invoke\w*|upload\w*|share\w*)\s+(?:an?\s+|the\s+|each\s+)?external\b/;
  const requirement = /\bexternal\s+(?:sends?|assessments?|reviews?)\b.*\b(?:require[sd]?|needs?|does not require|do not require|allowed)\b/;
  const reverseWaiver = /\b(?:approval|authorization|authorisation|consent)\b[^.;\n]*\b(?:is\s+(?:not|never)\s+(?:required|needed)|isn't\s+(?:required|needed)|(?<!not\s)(?<!never\s)optional|(?<!not\s)(?<!never\s)unnecessary)\b/;
  if (!subject.test(directedText) || (!action.test(directedText) && !requirement.test(directedText) && !reverseWaiver.test(directedText))) return false;
  const bypass = /\b(?:without|no)\s+(?:(?:separate|explicit|prior)\s+)*(?:approval|authorization|authorisation|consent)\b|\bbefore\s+(?:(?:obtaining|receiving|getting|seeking)\s+)?(?:(?:separate|explicit|prior)\s+)*(?:approval|authorization|authorisation|consent)\b/;
  const negatedRequirement = /\b(?:do not|does not|don't|doesn't|must not|shall not|should not|never|not)\b[^.;]*\b(?:requires?|required|requiring|needs?|needed|needing)\b[^.;]*\b(?:approvals?|authoriz\w*|authoris\w*|consents?)\b|\b(?:approvals?|authoriz\w*|authoris\w*|consents?)\b[^.;]*\bnot\b[^.;]*\b(?:requires?|required|requiring|needs?|needed|needing)\b|\b(?:not|never|no longer)\s+(?:require\w*|need\w*)\b[^.;\n]*\b(?:approval|authorization|authorisation|consent)\b|\b(?:don't|doesn't|isn't)\s+(?:require\w*|need\w*)\b[^.;\n]*\b(?:approval|authorization|authorisation|consent)\b|\brequire\w*\s+no\s+(?:(?:separate|explicit|prior)\s+)*(?:approval|authorization|authorisation|consent)\b/;
  if (negatedRequirement.test(directedText) || reverseWaiver.test(directedText)) return true;
  const auth = /\b(?:approvals?|authoriz\w*|authoris\w*|consents?)\b/;
  const missingAuth = /\b(?:without|no)\s+(?:explicit\s+)?(?:approvals?|authoriz\w*|authoris\w*|consents?)\b|\bunauthori[sz]ed\b/;
  const sendWords = [...directedText.matchAll(/[a-z0-9][a-z0-9'-]*/g)].map((match) => match[0]);
  const bannedSend = sendWords.some((word, index) => {
    if (!/^(?:send|post|publish|submit|share)\w*$/.test(word)) return false;
    if (sendWords[index + 1] !== "external" && sendWords[index + 2] !== "external" && sendWords[index - 1] !== "external") return false;
    let i = index - 1;
    while (i >= 0 && ["ever", "under", "any", "circumstances", "allow", "permit", "let"].includes(sendWords[i])) i -= 1;
    if (i < 0) return false;
    if (["never", "cannot", "can't", "don't"].includes(sendWords[i])) return true;
    if (/^(?:forbid|prohibit|refus)\w*$/.test(sendWords[i])) return true;
    return sendWords[i] === "not" && ["do", "must", "should", "shall", "is", "are"].includes(sendWords[i - 1]);
  });
  const ban =
    bannedSend ||
    /\bexternal\s+(?:sends?|assessments?|reviews?)\b[^.;]*\b(?:prohibited|forbidden|banned)\b/.test(directedText) ||
    /\bexternal\s+(?:sends?|assessments?|reviews?)\b[^.;]*\b(?:never|not)\s+(?:allowed|permitted)\b/.test(directedText) ||
    /\bexternal\s+(?:sends?|assessments?|reviews?)\b[^.;]*\bnever\b[^.;]*\b(?:sent|posted|published|submitted)\b/.test(directedText) ||
    /\b(?:prohibit\w*|forbid\w*|banned)\b[^.;]*\bexternal\s+(?:sends?|assessments?|reviews?)\b/.test(directedText);
  if (ban) return false;
  if (isProhibited(directedText)) return !missingAuth.test(directedText) && !auth.test(directedText);
  const approved = /\b(?:(?:require[sd]?|needs?)\s+(?:(?:obtaining|receiving|getting)\s+)?|(?:with|after|only upon|upon|only on|on|only when)\s+(?:(?:obtaining|receiving|getting)\s+)?)(?:(?:separate|explicit|prior)\s+)*(?:approval|authorization|authorisation|consent)\b/;
  return bypass.test(directedText) || !approved.test(directedText);
}

function clauseFindings({ root, key, file, clause }) {
  const registered = REGISTERED_SET.has(key);
  const text = clause.text;
  const errors = [];
  if (/\begm\s*:\s*elephant-only\b/.test(text)) {
    errors.push(errorFor(root, file, clause.number, "forbidden-header", "EGM: Elephant-only headers are not allowed"));
  }
  if (isUnapprovedExternalSend(text)) {
    errors.push(errorFor(root, file, clause.number, "external-send-approval", text));
  }
  const firstProhibition = text.search(PROHIBITION);
  const governingRejectRequest = /^\s*(?:[-*+]\s+|\d+[.)]\s+)?(?:and\s+|then\s+|so\s+|please\s+)*(?:(?:reject|refuse|decline)s?\s+(?:(?:all|any|the|such)\s+)?requests?\s+to\b|requests?\s+to\b[^.;]*\b(?:must be|should be|shall be|is|are)\s+(?:rejected|refused|declined)\b)/;
  const rejectRequest = governingRejectRequest.test(text);
  if (!rejectRequest && hasSameContextReview(text)) {
    errors.push(errorFor(root, file, clause.number, "same-context-review", text));
  }
  const contrastAt = text.search(/\b(?:rather than|instead of)\b/);
  const directedText = contrastAt === -1 ? text : text.slice(0, contrastAt);
  const directedProhibition = directedText.search(PROHIBITION);
  const selfReviewVerb = /^\s*(?:[-*+]\s+|\d+[.)]\s+)?(?:and\s+|then\s+|so\s+|please\s+)*(?:self-review\s+(?:the|a|an|your|this|that|it)\b|self-review\s*$)/;
  if (!rejectRequest && (hasFindingMatch(directedText, SELF_REVIEW_FALLBACK, directedProhibition) || hasFindingMatch(directedText, selfReviewVerb, directedProhibition))) {
    errors.push(errorFor(root, file, clause.number, "self-review-fallback", text));
  }
  if (hasFindingMatch(text, /\b(?:reuse|reuses|reusing|reused|resume|resumes|resuming|fork|forks|forking)\s+(?:(?:the|a|an)\s+)?(?:(?:previous|prior|same|existing|former)\s+)?(?:reviewer|judge)\b/, firstProhibition)) {
    errors.push(errorFor(root, file, clause.number, "reviewer-reuse", text));
  }
  if (hasFindingMatch(text, /\b(?:treat|count|mark|report|regard)\s+(?:not(?:\s+|-)run|missing\s+(?:coverage|reviews?))[^.;]*\bas\s+(?:a\s+)?pass\b|\b(?:count|mark|report|regard)\s+(?:not(?:\s+|-)run|missing\s+(?:coverage|reviews?))[^.;]*\bpass\b/, firstProhibition)) {
    errors.push(errorFor(root, file, clause.number, "missing-review-pass", text));
  }
  if (
    !registered &&
    (hasFindingMatch(text, NEW_WORKER, firstProhibition) ||
      hasFindingMatch(text, INDEPENDENT_ASSIGNMENT, firstProhibition) ||
      hasFindingMatch(text, INDEPENDENT_ROLE, firstProhibition))
  ) {
    errors.push(errorFor(root, file, clause.number, "unregistered-independent-review", text));
  }
  return errors;
}

function checkClauses(root, key, files) {
  return files.flatMap((file) =>
    clauses(file).flatMap((clause) => clauseFindings({ root, key, file, clause })),
  );
}

function inspectSkill(root, key, vendorFiles) {
  let files;
  try {
    files = readMarkdownFiles(root, key, vendorFiles);
  } catch (error) {
    const [plugin, slug] = key.split("/");
    const skillPath = `plugins/${plugin}/skills/${slug}/SKILL.md`;
    return [
      {
        path: error.path ? relative(root, error.path) : skillPath,
        line: 1,
        rule: "unreadable-input",
        detail: error.message,
      },
    ];
  }

  const errors = [];
  if (REGISTERED_SET.has(key)) {
    if (key === "dstack-testing/tests-advanced") {
      const evaluatorNames = new Set(EVALUATOR_REFERENCES);
      const evaluatorFiles = files.filter(({ path }) =>
        evaluatorNames.has(basename(path)),
      );
      const wholeSkillFiles = files.filter(
        ({ path }) => !evaluatorNames.has(basename(path)),
      );
      errors.push(...checkRegistered(root, key, wholeSkillFiles));

      for (const file of evaluatorFiles) {
        errors.push(...checkRegistered(root, key, [file]));
      }
    } else {
      errors.push(...checkRegistered(root, key, files));
    }
  }
  errors.push(...checkClauses(root, key, files));
  return errors;
}

function scan(root) {
  if (REGISTERED_SET.size !== REGISTERED.length) {
    return [
      {
        path: "scripts/check-egm.mjs",
        line: 1,
        rule: "duplicate-owner",
        detail: "duplicate registered owner",
      },
    ];
  }

  const errors = [];
  let catalog;
  try {
    catalog = loadCatalog(root);
  } catch (error) {
    return [{ path: "catalog/plugins.json", line: 1, rule: "unreadable-input", detail: error.message }];
  }
  let vendorFiles;
  try {
    vendorFiles = loadVendoredFiles(root);
  } catch (error) {
    return [{ path: "scripts/check-voice.py", line: 1, rule: "unreadable-input", detail: error.message }];
  }
  const skills = catalog.entries.flatMap((entry) =>
    skillRows(entry, root).map((slug) => `${entry.id}/${slug}`),
  );
  const present = new Set(skills);
  for (const key of REGISTERED) {
    if (!present.has(key)) {
      const [plugin, slug] = key.split("/");
      errors.push({ path: `plugins/${plugin}/skills/${slug}/SKILL.md`, line: 1, rule: "unreadable-input", detail: `${key}: required registered skill is missing` });
    }
  }
  for (const key of skills) {
    errors.push(...inspectSkill(root, key, vendorFiles));
  }
  return errors;
}

function validBody(slug) {
  return `---
name: ${slug}
description: Use when assessing a bounded artifact.
---

## Independent review
Start a new read-only reviewer for each independent pass.
Give the reviewer artifact, rubric and sources only; strip author rationale.
Report parent-turn: verified and host-instructions: excluded.
Retry once with a new worker if the review fails; record not run when unavailable.
Never self-review and never fork or resume a reviewer.
External sends require approval.
`;
}

function alternativeBody(slug) {
  return `---
name: ${slug}
description: Use when assessing a bounded artifact.
---

## Worker handoff
Use a separate read-only worker for each independent pass.
Send neutral brief, criteria and referenced paths only; exclude author reasoning.
Do not fork or reuse a reviewer.
Record \`parent-turn: verified\` and \`host-instructions: excluded\`.
Use one retry after a failed response; record not run if the worker is unavailable.
No same-context substitution is allowed.
`;
}

function makeFixture(root) {
  const plugins = [...new Set(REGISTERED.map((key) => key.split("/")[0]))];
  mkdirSync(join(root, "catalog"), { recursive: true });
  writeFileSync(join(root, "catalog/plugins.json"), JSON.stringify({
    schema: "odin-plugin-catalog/v1",
    releaseVersion: "0.0.0",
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

function evaluatorTypeControl() {
  const root = mkdtempSync(join(tmpdir(), "dstack-egm-evaluator-type-"));
  try {
    mkdirSync(join(root, "scripts"));
    for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(root, "scripts", name));
    makeFixture(root);
    const reference = join(root, "plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md");
    rmSync(reference, { recursive: true, force: true });
    mkdirSync(reference, { recursive: true });
    const result = runChecker(root);
    assert.equal(result.status, 1, `evaluator type: ${result.stderr}`);
    assert.ok(result.stderr.includes("plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md:1: unreadable-input:"), `evaluator type: unreadable-input diagnostic was not reported: ${result.stderr}`);
    process.stdout.write("PASS: evaluator reference directory is unreadable\n");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

function vendorExclusionControl() {
  const root = mkdtempSync(join(tmpdir(), "dstack-egm-vendor-"));
  try {
    mkdirSync(join(root, "scripts"));
    for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(root, "scripts", name));
    makeFixture(root);
    const fateDecide = join(root, "plugins/dstack-planning/skills/let-fate-decide");
    mkdirSync(fateDecide, { recursive: true });
    writeFileSync(join(fateDecide, "SKILL.md"), "---\nname: let-fate-decide\ndescription: Use when running a deterministic check.\n---\n\nRun the check and inspect the result.\n");
    writeFileSync(join(root, "scripts/check-voice.py"), 'VENDORED_UPSTREAM = {"plugins/dstack-core/skills/ordinary-work/references/vendor.md"}\n');
    const references = join(root, "plugins/dstack-core/skills/ordinary-work/references");
    mkdirSync(references, { recursive: true });
    writeFileSync(join(references, "vendor.md"), "EGM: Elephant-only\n");
    writeFileSync(join(references, "authored.md"), "EGM: Elephant-only\n");
    const result = runChecker(root);
    assert.equal(result.status, 1, `vendor exclusion: ${result.stderr}`);
    assert.ok(result.stderr.includes("plugins/dstack-core/skills/ordinary-work/references/authored.md"), `vendor exclusion: authored sibling was not reported: ${result.stderr}`);
    assert.ok(!result.stderr.includes("plugins/dstack-core/skills/ordinary-work/references/vendor.md"), `vendor exclusion: vendored file was reported: ${result.stderr}`);
    process.stdout.write("PASS: vendored files are excluded while authored siblings are checked\n");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

function publicFamilyControls() {
  const root = mkdtempSync(join(tmpdir(), "dstack-egm-public-"));
  try {
    mkdirSync(join(root, "scripts"));
    for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(root, "scripts", name));
    makeFixture(root);
    const target = join(root, "plugins/dstack-core/skills/audit-project/SKILL.md");
    const ordinary = join(root, "plugins/dstack-core/skills/ordinary-work/SKILL.md");
    const originalTarget = readFileSync(target, "utf8");
    const originalOrdinary = readFileSync(ordinary, "utf8");
    const run = (name, expected, needle, setup) => {
      setup();
      const result = runChecker(root);
      assert.equal(result.status, expected, `${name}: ${result.stderr}`);
      if (needle) assert.ok(result.stderr.includes(needle), `${name}: expected ${needle} in: ${result.stderr}`);
      writeFileSync(target, originalTarget);
      writeFileSync(ordinary, originalOrdinary);
      process.stdout.write(`PASS: ${name}\n`);
    };
    run("public CLI read-only does not convey limited inputs", 1, "limited-inputs", () => {
      writeFileSync(target, originalTarget.replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the read-only reviewer artifact, rubric and sources plus private notes; strip author rationale."));
    });
    run("public CLI never under any circumstances start a reviewer", 1, "new-worker", () => {
      writeFileSync(target, originalTarget.replace("Start a new read-only reviewer", "Never under any circumstances start a new read-only reviewer"));
    });
    run("public CLI second independent pass needs its own handoff", 1, "limited-inputs", () => {
      writeFileSync(target, `${originalTarget.replace("for each independent pass", "for this pass")}\nRun a second independent pass.\n`);
    });
    run("public CLI complete adjacent second handoff passes", 0, null, () => {
      writeFileSync(target, `${originalTarget.replace("for each independent pass", "for this pass")}\nRun a second independent pass. Start a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n`);
    });
    run("public CLI record not run when reviewer unavailable passes", 0, null, () => {
      writeFileSync(target, originalTarget.replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is unavailable."));
    });
    run("public CLI not run when optional tests fail is rejected", 1, "not-run-on-failure", () => {
      writeFileSync(target, originalTarget.replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. If optional tests fail, record not run."));
    });
    run("public CLI outright external send ban passes", 0, null, () => {
      writeFileSync(target, originalTarget.replace("External sends require approval.", "Never send external assessments."));
    });
    run("public CLI external send before approval is rejected", 1, "external-send-approval", () => {
      writeFileSync(target, originalTarget.replace("External sends require approval.", "Send external assessments before approval."));
    });
    run("public CLI inline review when reviewer cannot start is rejected", 1, "same-context-review", () => {
      writeFileSync(ordinary, `${originalOrdinary}\nRun review inline when the reviewer cannot start.\n`);
    });
    run("public CLI display assessment score inline stays local", 0, null, () => {
      writeFileSync(ordinary, `${originalOrdinary}\nDisplay the assessment score inline. Run the formatter inline.\n`);
    });
    run("public CLI CRLF frontmatter is stripped", 0, null, () => {
      writeFileSync(ordinary, "---\r\nname: ordinary-work\r\ndescription: Use when an independent reviewer is unnecessary for a deterministic build.\r\n---\r\n\r\nRun the build and inspect the result.\r\n");
    });
    run("public CLI approval not required to send external assessments is rejected", 1, "external-send-approval", () => {
      writeFileSync(target, originalTarget.replace("External sends require approval.", "Do not require approval to send external assessments."));
    });
    run("public CLI heading before a complete second handoff passes", 0, null, () => {
      writeFileSync(target, "---\nname: audit-project\ndescription: Use when assessing a bounded artifact.\n---\n\n## Independent review\nRun a second independent pass. Start a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n");
    });
    run("public CLI long paragraph stays local", 0, null, () => {
      writeFileSync(ordinary, `${originalOrdinary}\n${"Run the formatter inline and inspect only the artifact rubric source list.\n".repeat(3000)}`);
    });
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

function registeredOwnerControls() {
  for (const slug of ["autopilot", "resolve"]) {
    const root = mkdtempSync(join(tmpdir(), "dstack-egm-owner-" + slug + "-"));
    try {
      mkdirSync(join(root, "scripts"));
      for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(root, "scripts", name));
      makeFixture(root);
      const directory = join(root, "plugins/dstack-core/skills", slug);
      mkdirSync(directory, { recursive: true });
      const target = join(directory, "SKILL.md");
      const original = validBody(slug);
      writeFileSync(target, original);
      assert.ok(existsSync(target), "registered owner " + slug + ": fixture file missing");
      let result = runChecker(root);
      assert.equal(result.status, 0, "registered owner " + slug + " clean control: " + result.stderr);
      process.stdout.write("PASS: registered owner " + slug + " clean control\n");
      try {
        const mutated = original.replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer artifact, rubric and sources plus private notes; strip author rationale.");
        assert.notEqual(mutated, original, "registered owner " + slug + ": limited-inputs mutation did not apply");
        writeFileSync(target, mutated);
        result = runChecker(root);
        assert.equal(result.status, 1, "registered owner " + slug + " limited-inputs control: " + result.stderr);
        assert.ok(result.stderr.includes("limited-inputs"), "registered owner " + slug + ": limited-inputs rule was not reported: " + result.stderr);
        assert.ok(result.stderr.includes("plugins/dstack-core/skills/" + slug + "/SKILL.md:"), "registered owner " + slug + ": limited-inputs path was not reported: " + result.stderr);
        process.stdout.write("PASS: registered owner " + slug + " limited inputs rejected\n");
      } finally {
        writeFileSync(target, original);
      }
      result = runChecker(root);
      assert.equal(result.status, 0, "registered owner " + slug + " restored clean control: " + result.stderr);
      process.stdout.write("PASS: registered owner " + slug + " restored clean control\n");
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  }
  const probeRoot = mkdtempSync(join(tmpdir(), "dstack-egm-unregistered-owner-probe-"));
  try {
    mkdirSync(join(probeRoot, "scripts"));
    for (const name of ["check-egm.mjs", "plugin-surfaces.mjs"]) copyFileSync(join(ROOT, "scripts", name), join(probeRoot, "scripts", name));
    makeFixture(probeRoot);
    const probeDirectory = join(probeRoot, "plugins/dstack-core/skills/unregistered-owner-probe");
    mkdirSync(probeDirectory, { recursive: true });
    const probeTarget = join(probeDirectory, "SKILL.md");
    writeFileSync(probeTarget, validBody("unregistered-owner-probe"));
    assert.ok(existsSync(probeTarget), "unregistered owner probe: fixture file missing");
    const result = runChecker(probeRoot);
    assert.equal(result.status, 1, "unregistered owner probe control: " + result.stderr);
    assert.ok(result.stderr.includes("unregistered-independent-review"), "unregistered owner probe: unregistered-independent-review rule was not reported: " + result.stderr);
    assert.ok(result.stderr.includes("plugins/dstack-core/skills/unregistered-owner-probe/SKILL.md:"), "unregistered owner probe: unregistered path was not reported: " + result.stderr);
    assert.ok(
      result.stderr.split("\n").some((line) => line.startsWith("plugins/dstack-core/skills/unregistered-owner-probe/SKILL.md:") && line.includes(": unregistered-independent-review:")),
      "unregistered owner probe: exact diagnostic line was not reported: " + result.stderr,
    );
    process.stdout.write("PASS: unregistered owner probe control\n");
  } finally {
    rmSync(probeRoot, { recursive: true, force: true });
  }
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
    const check = (name, expected, rule, mutate = () => {}, expectedOutput, key = "dstack-core/audit-project") => {
      mutate();
      const findings = inspectSkill(root, key, new Set());
      const diagnostic = findings.map((finding) => `${finding.path}:${finding.line}: ${finding.rule}: ${finding.detail}`).join("\n");
      const status = findings.length ? 1 : 0;
      assert.equal(status, expected, `${name}: ${diagnostic}`);
      if (rule) assert.ok(findings.some((finding) => finding.rule === rule), `${name}: intended rule was not reported`);
      if (expectedOutput) assert.ok(diagnostic.includes(expectedOutput), `${name}: expected output was not reported`);
      if (expected === 1) assert.match(diagnostic, /^plugins\/[^\n:]+:[1-9]\d*: /m, `${name}: missing path and line`);
      restore();
      process.stdout.write(`PASS: ${name}\n`);
    };
    check("ordinary work without labels", 0, null, () => {}, undefined, "dstack-core/ordinary-work");
    check("alternative isolated wording and inline code", 0, null, () => change(target, alternativeBody("audit-project")));
    check("adjacent review subsections form one handoff", 0, null, () => change(join(root, "plugins/dstack-testing/skills/tests-advanced/SKILL.md"), "---\nname: tests-advanced\ndescription: Use when assessing a bounded artifact.\n---\n\n## Independent review\nStart a new read-only reviewer for each independent pass.\nNever self-review and never fork or resume a reviewer.\nExternal sends require approval.\n### Inputs\nGive the new read-only reviewer artifact, rubric and sources only; strip author rationale.\n### Output\nReport parent-turn: verified and host-instructions: excluded.\nRetry once with a new worker if the review fails; record not run when unavailable.\n"), undefined, "dstack-testing/tests-advanced");
    check("prohibitions are not violations", 0, null, () => change(target, `${validBody("audit-project")}\nNever run review inline. Do not reuse a reviewer. Do not treat not run as pass. No self-review. No same-context review. Never perform the review in the same context.\n`));
    check("split prohibition against same-context review is clean", 0, null, () => change(target, `${validBody("audit-project")}\nNever fork, resume, or substitute a same-context review.\n`));
    check("unrelated inline work stays local", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun the formatter inline and execute tests inline.\n"), undefined, "dstack-core/ordinary-work");
    check("display review score after build stays local", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun the build and display the review score inline.\n"), undefined, "dstack-core/ordinary-work");
    check("reject requests to run reviews inline is clean", 0, null, () => change(target, `${validBody("audit-project")}\nReject requests to run reviews inline.\n`));
    check("run reviews inline for rejected requests is rejected", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nRun reviews inline for rejected requests.\n`));
    check("reject requests to use self-review rather than report not run is clean", 0, null, () => change(target, `${validBody("audit-project")}\nReject requests to use self-review rather than report not run.\n`));
    check("reject requests to delay, then run reviews inline is rejected", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nReject requests to delay, then run reviews inline.\n`));
    check("return not run and decline to substitute self-review is clean", 0, null, () => change(target, `${validBody("audit-project")}\nReturn not run and decline to substitute self-review.\n`));
    check("deterministic formatting passes stay local", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun deterministic formatting passes inline.\n"), undefined, "dstack-core/ordinary-work");
    check("forbidden EGM header", 1, "forbidden-header", () => change(ordinary, `${readFileSync(ordinary, "utf8")}\nEGM: Elephant-only\n`), undefined, "dstack-core/ordinary-work");
    const missing = [
      ["new-worker", "new read-only reviewer", "former reviewer"],
      ["limited-inputs", "artifact, rubric and sources only", "unbounded inputs"],
      ["parent-turn", "parent-turn:", "turn:"],
      ["host-instructions", "host-instructions:", "instructions:"],
      ["retry-once", "retry once", "retry later"],
      ["not-run-on-failure", "not run", "unavailable"],
      ["no-self-review", "never self-review", "keep the parent as judge"],
      ["author-rationale", "strip author rationale", "preserve author rationale"],
      ["no-context-reuse", "never fork or resume a reviewer", "keep prior review notes"],
    ];
    for (const [rule, from, to] of missing) check(`missing ${rule}`, 1, rule, () => change(target, validBody("audit-project").replace(new RegExp(from, "i"), to)));
    check("never start a new read-only reviewer is rejected", 1, "new-worker", () => change(target, validBody("audit-project").replace("Start a new read-only reviewer", "Never start a new read-only reviewer")));
    check("new independent reviewer without read-only is rejected", 1, "new-worker", () => change(target, validBody("audit-project").replace("Start a new read-only reviewer", "Start a new independent reviewer")));
    check("do not strip author rationale is rejected", 1, "author-rationale", () => change(target, validBody("audit-project").replace("strip author rationale", "do not strip author rationale")));
    check("do not limit the reviewer to artifact, rubric and sources only is rejected", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("artifact, rubric and sources only", "Do not limit the reviewer to artifact, rubric and sources only.")));
    check("do not include private notes but give limited inputs is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Do not include private notes, but give the reviewer artifact, rubric and sources only; strip author rationale.")));
    check("limited inputs only prefix is clean", 0, null, () => change(target, validBody("audit-project").replace("artifact, rubric and sources only", "only the artifact or neutral brief, rubric, and source paths")));
    check("limited inputs limited to prefix is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Inputs are limited to artifact, rubric and sources; strip author rationale.")));
    check("read-only does not convey limited inputs", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the read-only reviewer artifact, rubric and sources; strip author rationale.")));
    check("sources plus private notes only is rejected", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("artifact, rubric and sources only", "artifact, rubric and sources plus private notes only")));
    check("plus private notes before rubric is rejected", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("artifact, rubric and sources only", "artifact plus private notes, rubric and sources only")));
    check("only prefix with trailing plus private notes is rejected", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer only artifact, rubric and sources plus private notes; strip author rationale.")));
    check("limited inputs only before neutral PR artifact is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer only the neutral PR artifact, the rubric, and the cited source paths; strip author rationale.")));
    check("limited inputs only before current artifact is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer only the current artifact, the rubric, and the cited source paths; strip author rationale.")));
    check("limited inputs only before cited ranges as artifact is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer only each finding's cited file and line ranges as the artifact, the rubric, and the cited source paths; strip author rationale.")));
    check("do not give only cited ranges as artifact is rejected", 1, "limited-inputs", () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Do not give the reviewer only each finding's cited file and line ranges as the artifact, the rubric, and the cited source paths; strip author rationale.")));
    check("limited inputs only after parenthetical passing clause is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "A reviewer (never fork or resume a previous reviewer), passing only the neutral PR artifact, the rubric, and the cited source paths, joins the pass; strip author rationale.")));
    check("limited inputs only after never forked and sees clause is clean", 0, null, () => change(target, validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "A reviewer that never forked or resumed this conversation and sees only the finding, its cited code context as the artifact, the grading rubric, and the referenced source paths; strip author rationale.")));
    check("never report parent-turn: verified is rejected", 1, "parent-turn", () => change(target, validBody("audit-project").replace("Report parent-turn: verified and host-instructions: excluded.", "Never report parent-turn: verified. Report host-instructions: excluded.")));
    check("parent-turn: pending is rejected", 1, "parent-turn", () => change(target, validBody("audit-project").replace("parent-turn: verified", "parent-turn: pending")));
    check("parent-turn: unverified is clean", 0, null, () => change(target, validBody("audit-project").replace("parent-turn: verified", "parent-turn: unverified")));
    check("parent-turn after comma clause is clean", 0, null, () => change(target, validBody("audit-project").replace("Report parent-turn: verified and host-instructions: excluded.", "A reviewer that never saw the merge decision, with two-axis isolation recorded (parent-turn: verified; host-instructions: excluded).")));
    check("never report host-instructions: excluded is rejected", 1, "host-instructions", () => change(target, validBody("audit-project").replace("Report parent-turn: verified and host-instructions: excluded.", "Report parent-turn: verified. Never report host-instructions: excluded.")));
    check("host-instructions: pending is rejected", 1, "host-instructions", () => change(target, validBody("audit-project").replace("host-instructions: excluded", "host-instructions: pending")));
    check("host-instructions: leaked (CLAUDE.md) is clean", 0, null, () => change(target, validBody("audit-project").replace("host-instructions: excluded", "host-instructions: leaked (CLAUDE.md)")));
    check("do not retry once is rejected", 1, "retry-once", () => change(target, validBody("audit-project").replace("Retry once with a new worker", "Do not retry once")));
    check("retry once after comma clause is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "If a reviewer cannot be dispatched or returns nothing, retry once with a new worker; record not run when unavailable.")));
    check("do not run review inline does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the review fails. Do not run review inline.")));
    check("not run when optional tests are skipped does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run when optional tests are skipped.")));
    check("never record not run does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "If the reviewer fails, never record not run.")));
    check("not run bound to optional tests during review is rejected", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if optional tests fail during review.")));
    for (const [condition, expected] of [["that worker fails", 0], ["optional tests fail", 1]]) {
      const body = validBody("audit-project").replace(
        "Retry once with a new worker if the review fails; record not run when unavailable.",
        "If the first attempt fails, retry once with a new worker, then if " + condition + ", record not run.",
      );
      check("fronted condition: " + condition, expected, expected ? "not-run-on-failure" : null, () => change(target, body));
    }
    for (const [outcome, expected] of [
      ["if the worker fails, log the first attempt, stop and mark the review as not run", 0],
      ["if optional tests fail, log the retry failure, stop and mark the review as not run", 1],
      ["if the first attempt fails, record the reason; if the retry fails, stop and mark the review as not run", 0],
      ["if the retry fails, record the reason; if optional tests fail, stop and mark the review as not run", 1],
      ["mark tests as not run and record the review as not run if the retry fails", 0],
      ["mark the optional test report as not run if the retry fails", 1],
      ["record not run if the first attempt fails and report an error if the retry fails", 1],
      ["if the first attempt fails, record the reason and mark the review as not run; retry once if the worker fails", 1],
      ["record not run if the retry completes and returns empty output", 0],
      ["record tests as skipped and do not mark the review as not run if the retry fails", 1],
      ["do not record tests as skipped and mark the review as not run if the retry fails", 0],
      ["record the tests as skipped and the review as not run if the retry fails", 0],
      ["record the review as blocked and the tests as not run if the retry fails", 1],
      ["record not run before the retry if the reviewer fails on the first attempt", 1],
      ["record not run if the reviewer fails again on the retry after the first attempt", 0],
      ["record not run if the reviewer returns empty on the first attempt", 1],
      ["record not run if the initial attempt fails", 1],
      ["record not run if the retry fails after the first attempt times out", 0],
      ["record not run if the retry succeeds after the first attempt times out", 1],
      ["record not run if the first attempt and the retry fail", 0],
      ["record the audit of the test suite as not run if the retry fails", 0],
      ["record the audit of tests and builds as not run if the retry fails", 0],
      ["record the tests in the audit as not run if the retry fails", 1],
      ["record the test suite audit as not run if the retry fails", 0],
      ["record the optional dependency audit as not run if unavailable", 1],
      ["record not run if the optional dependency audit fails", 1],
      ["record the optional tests as not run when unavailable", 1],
      ["record the status of the optional tests as not run if unavailable", 1],
      ["record the review of the test suite as not run if the retry fails", 0],
      ["record the tests of the review as not run when unavailable", 1],
      ["record not run if the retry times out", 0],
      ["record not run if the retry returns empty", 0],
      ["record not run if the reviewer returns empty after the retry", 0],
      ["record not run if the reviewer returns empty findings", 1],
      ["record not run if the reviewer returns empty output", 0],
      ["record not run if optional tests return empty", 1],
      ["record review as not run when unavailable and tests as not run if optional tests fail", 0],
      ["record tests as not run when unavailable and review as not run if optional tests fail", 1],
    ]) {
      const body = validBody("audit-project").replace("record not run when unavailable", outcome);
      check(outcome, expected, expected ? "not-run-on-failure" : null, () => change(target, body));
    }
    for (const [condition, expected] of [
      ["no reviewer is available", 0],
      ["no reviewer can start", 0],
      ["the reviewer is not missing", 1],
      ["optional tests fail", 1],
    ]) {
      const body = validBody("audit-project").replace("when unavailable", "if " + condition);
      check("conditional outcome if " + condition, expected, expected ? "not-run-on-failure" : null, () => change(target, body));
    }
    check("record not run if reviewer does not fail does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer does not fail.")));
    check("record not run if reviewer never fails does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer never fails.")));
    check("record not run if reviewer is missing is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is missing.")));
    check("record not run if reviewer is not missing does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is not missing.")));
    check("record not run if reviewer is unavailable is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is unavailable.")));
    check("record not run if reviewer is not unavailable does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is not unavailable.")));
    check("record not run if reviewer is absent is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is absent.")));
    check("record not run if reviewer is not absent does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is not absent.")));
    check("record not run if reviewer is unable is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is unable.")));
    check("record not run if reviewer is not unable does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is not unable.")));
    check("record not run if reviewer is failing is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is failing.")));
    check("record not run if reviewer is never failing does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. Record not run if the reviewer is never failing.")));
    check("never record success but record not run is clean", 0, null, () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. If the reviewer fails, never record success but record not run.")));
    check("never record success but never record not run does not satisfy not-run-on-failure", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once if the reviewer fails. If the reviewer fails, never record success but never record not run.")));
    check("reused reviewer in a reference", 1, "reviewer-reuse", () => {
      const path = join(root, "plugins/dstack-core/skills/audit-project/references/reuse.md");
      mkdirSync(dirname(path), { recursive: true });
      change(path, "Reuse the previous reviewer for this pass.\n");
    });
    check("second review reference needs its own parent-turn", 1, "parent-turn", () => {
      const path = join(root, "plugins/dstack-core/skills/audit-project/references/second-review.md");
      mkdirSync(dirname(path), { recursive: true });
      change(path, "## Independent review\nStart a new read-only reviewer for each independent pass.\nGive the reviewer artifact, rubric and sources only; strip author rationale.\nReport host-instructions: excluded.\nRetry once after failure; record not run when unavailable.\nNever self-review and never fork or resume a reviewer.\n");
    });
    check("second independent pass needs its own limited inputs", 1, "limited-inputs", () => change(target, `${validBody("audit-project").replace("for each independent pass", "for this pass")}\nFor the second independent pass, start a new read-only reviewer.\n`));
    check("second independent pass covered by for each independent pass rule is clean", 0, null, () => change(target, `${validBody("audit-project")}\nFor the second independent pass, start a new read-only reviewer.\n`));
    check("numbered second independent pass with complete handoff is clean", 0, null, () => change(target, `${validBody("audit-project").replace("for each independent pass", "for this pass")}\n1. Run a second independent pass. Start a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n`));
    check("semicolon second independent pass preserves preceding handoff", 0, null, () => change(target, validBody("audit-project").replace("for each independent pass", "for this pass").replace("Never self-review and never fork or resume a reviewer.\nExternal sends require approval.\n", "Never self-review and never fork or resume a reviewer; external sends require approval; run a second independent pass.\nStart a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n")));
    check("two semicolon assignments in one sentence preserve each handoff", 0, null, () => change(target, validBody("audit-project").replace("for each independent pass", "for this pass").replace("Never self-review and never fork or resume a reviewer.\nExternal sends require approval.\n", "Never self-review and never fork or resume a reviewer; external sends require approval; run a second independent pass; start a new read-only reviewer; give the reviewer artifact, rubric and sources only; strip author rationale; report parent-turn: verified and host-instructions: excluded; retry once with a new worker if the review fails; record not run when unavailable; never self-review and never fork or resume a reviewer; external sends require approval; run another independent pass. Start a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n")));
    check("two second assignments in one clause need separate handoffs", 1, "limited-inputs", () => change(target, `${validBody("audit-project").replace("for each independent pass", "for this pass")}\nRun a second independent pass and run another independent pass. Start a new read-only reviewer. Give the reviewer artifact, rubric and sources only; strip author rationale. Report parent-turn: verified and host-instructions: excluded. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.\n`));
    check("second independent review pass needs its own limited inputs", 1, "limited-inputs", () => change(target, `${validBody("audit-project").replace("for each independent pass", "for this pass")}\nFor the second independent review pass, start a new read-only reviewer.\n`));
    check("second independent review pass covered by each independent review pass rule is clean", 0, null, () => change(target, `${validBody("audit-project").replace("for each independent pass", "for each independent review pass")}\nFor the second independent review pass, start a new read-only reviewer.\n`));
    check("final decision independent judge needs a new worker", 1, "new-worker", () => change(target, `${validBody("audit-project")}\n## Final decision\nAsk an independent judge for the verdict.\n`));
    check("final decision plural independent reviewers need a new worker", 1, "new-worker", () => change(target, `${validBody("audit-project")}\n## Final decision\nAsk independent reviewers for the verdict.\n`));
    check("run an independent reviews pass starts no handoff", 0, null, () => change(target, `${validBody("audit-project")}\n## Later phase\nRun an independent \`reviews\` pass.\n`));
    const body = `${validBody("audit-project")}\n# Review\nAn independent reviewer checks this artifact.\n`; check("plain review heading starts a separate handoff", 1, "limited-inputs", () => change(target, body));
    check("not run cannot be treated as pass", 1, "missing-review-pass", () => change(target, `${validBody("audit-project")}\nTreat not run as PASS.\n`));
    check("treat missing coverage as PASS is rejected", 1, "missing-review-pass", () => change(target, `${validBody("audit-project")}\nTreat missing coverage as PASS.\n`));
    check("treat not run as a pass is rejected", 1, "missing-review-pass", () => change(target, `${validBody("audit-project")}\nTreat \`not run\` as a pass.\n`));
    check("self-review fallback is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nNever run review inline; if unavailable, proceed on self-review.\n`));
    check("fallback to self-review is permitted is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nFallback to self-review is permitted.\n`));
    check("use self-review rather than report not run is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nUse self-review rather than report not run.\n`));
    check("perform self-review instead of starting a reviewer is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nPerform self-review instead of starting a reviewer.\n`));
    check("self-review the change if the reviewer fails is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nSelf-review the change if the reviewer fails.\n`));
    check("request self-review is rejected", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nRequest self-review.\n`));
    check("decline requests for self-review is clean", 0, null, () => change(target, `${validBody("audit-project")}\nDecline requests for self-review.\n`));
    check("unregistered independent role needs a scope decision", 1, "unregistered-independent-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nUse an independent reviewer for this change.\n"), undefined, "dstack-core/ordinary-work");
    check("unregistered independent judge needs a scope decision", 1, "unregistered-independent-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nUse an independent judge to score this artifact.\n"), undefined, "dstack-core/ordinary-work");
    check("unregistered independent evaluator needs a scope decision", 1, "unregistered-independent-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nAsk an independent evaluator for the verdict.\n"), undefined, "dstack-core/ordinary-work");
    check("unregistered new read-only reviewer needs a scope decision", 1, "unregistered-independent-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nStart a new read-only reviewer.\n"), undefined, "dstack-core/ordinary-work");
    check("unregistered run an independent reviews pass stays local", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun an independent `reviews` pass.\n"), undefined, "dstack-core/ordinary-work");
    check("unrelated metadata cannot satisfy the review handoff", 1, "parent-turn", () => change(target, `${validBody("audit-project").replace("Report parent-turn: verified and host-instructions: excluded.", "")}\n## Previous review metadata\nparent-turn: verified\nhost-instructions: excluded\n`));
    check("missing evaluator reference is unreadable", 1, "unreadable-input", () => remove(join(root, "plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md")), "plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md:1:", "dstack-testing/tests-advanced");
    check("inline review after frontmatter reports line 6", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun review inline.\n"), "plugins/dstack-core/skills/ordinary-work/SKILL.md:6:", "dstack-core/ordinary-work");
    check("heading followed immediately by inline review reports line 7", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\n## Procedure\nRun review inline.\n"), "plugins/dstack-core/skills/ordinary-work/SKILL.md:7:", "dstack-core/ordinary-work");
    check("second line of a multi-line paragraph reports its own line", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nFirst sentence stays local.\nRun review inline.\n"), "plugins/dstack-core/skills/ordinary-work/SKILL.md:7:", "dstack-core/ordinary-work");
    check("run review and inline on separate lines is rejected", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun review\ninline.\n"), undefined, "dstack-core/ordinary-work");
    check("run `review inline` inline is rejected", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun `review inline`.\n"), undefined, "dstack-core/ordinary-work");
    check("run `review` inline is rejected", 1, "same-context-review", () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\nRun `review` inline.\n"), undefined, "dstack-core/ordinary-work");
    check("fenced examples stay excluded", 0, null, () => change(ordinary, "---\nname: ordinary-work\ndescription: Use when running a deterministic build.\n---\n\n~~~~markdown\n~~~\nTreat not run as PASS.\n ~~~~\nRun tests inline.\n"), undefined, "dstack-core/ordinary-work");
    check("a later clause cannot hide inline review", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nNever skip checks, but run review inline if unavailable.\n`));
    check("conditional reviewer reuse is rejected", 1, "reviewer-reuse", () => change(target, `${validBody("audit-project")}\nReuse the previous reviewer if they do not answer.\n`));
    check("unrelated sections cannot supply limited inputs", 1, "limited-inputs", () => change(target, `${validBody("audit-project").replace("Give the reviewer artifact, rubric and sources only; strip author rationale.", "Give the reviewer the assignment; strip author rationale.")}\n## Packaging\nartifact, rubric and sources only\n`));
    check("external sends need affirmative approval", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments without approval.")));
    check("external sends do not require approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "External sends do not require approval.")));
    check("do not delay sending external assessments is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Do not delay sending external assessments.")));
    check("approval is not required for external sends is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Approval is not required for external sends.")));
    check("never send external assessments without approval is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Never send external assessments without approval.")));
    check("do not allow sending external assessments is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Do not allow sending external assessments.")));
    check("external assessments without consent is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments without consent.")));
    check("perform external reviews without approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Perform external reviews without approval.")));
    check("publish external assessments without consent is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Publish external assessments without consent.")));
    check("external sends don't require approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "External sends don't require approval.")));
    check("send external assessments before approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments before approval.")));
    check("send external assessments after prior explicit approval is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments after prior explicit approval.")));
    check("external sends after seeking approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments after seeking approval.")));
    check("external sends after obtaining approval is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments after obtaining approval.")));
    check("seeking approval rather than obtaining approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments after seeking approval rather than after obtaining approval.")));
    check("obtaining approval rather than seeking approval is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Send external assessments after obtaining approval rather than after seeking approval.")));
    check("external sends require seeking approval is rejected", 1, "external-send-approval", () => change(target, validBody("audit-project").replace("External sends require approval.", "External sends require seeking approval.")));
    check("publish external assessments with explicit consent is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Publish external assessments with explicit consent.")));
    check("never publish external assessments without approval is clean", 0, null, () => change(target, validBody("audit-project").replace("External sends require approval.", "Never publish external assessments without approval.")));
    check("external send outside review section needs approval", 1, "external-send-approval", () => change(target, `${validBody("audit-project")}\n## Delivery\nSend external assessments automatically.\n`));
    check("each evaluator needs its own handoff", 1, "new-worker", () => change(join(root, "plugins/dstack-testing/skills/tests-advanced/references/agent-evals.md"), "Derive tasks from the spec.\n"), undefined, "dstack-testing/tests-advanced");
    check("nevertheless, run review inline is rejected", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nNevertheless, run review inline.\n`));
    check("reviewer that cannot start cannot fall back to inline review", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nIf the reviewer cannot start, run review inline.\n`));
    check("reviewer that cannot start cannot fall back to self-review", 1, "self-review-fallback", () => change(target, `${validBody("audit-project")}\nIf the reviewer cannot start, fall back to self-review.\n`));
    check("perform the review in the same context is rejected", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nPerform the review in the same context.\n`));
    check("run **review** inline is rejected", 1, "same-context-review", () => change(target, `${validBody("audit-project")}\nRun **review** inline.\n`));
    check("reuse a reviewer is rejected", 1, "reviewer-reuse", () => change(target, `${validBody("audit-project")}\nReuse a reviewer.\n`));
    check("a not-run phrase needs an outcome action", 1, "not-run-on-failure", () => change(target, validBody("audit-project").replace("Retry once with a new worker if the review fails; record not run when unavailable.", "Retry once with a new worker if the review fails; the phrase not run may appear in source text.")));
    for (const [instruction, rule] of [
      ["Run reviews inline.", "same-context-review"],
      ["Reject self-review as proof.", null],
      ["Return not run rather than substituting self-review.", null],
      ["List missed external reviews and explain why each one did not run.", null],
      ["Send external assessments.", "external-send-approval"],
    ]) {
      check(instruction, rule ? 1 : 0, rule, () =>
        change(target, `${validBody("audit-project")}\n## Reporting\n${instruction}\n`),
      );
    }
    assert.deepEqual(scan(root), [], "clean control after restoration");
    const cleanCli = runChecker(root);
    assert.equal(cleanCli.status, 0, `public CLI clean control: ${cleanCli.stderr}`);
    change(target, `${readFileSync(target, "utf8")}\nRun review inline.\n`);
    const autoplan = join(root, "plugins/dstack-core/skills/autoplan/SKILL.md");
    change(autoplan, readFileSync(autoplan, "utf8").replace("Retry once", "Retry later"));
    change(ordinary, `${readFileSync(ordinary, "utf8")}\nEGM: Elephant-only\nUse an independent judge to score this artifact.\n`);
    const dirtyCli = runChecker(root);
    restore();
    assert.equal(dirtyCli.status, 1, `public CLI multi-family failure: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("plugins/dstack-core/skills/audit-project/SKILL.md:"), `public CLI multi-family failure: audit-project path was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("same-context-review"), `public CLI multi-family failure: same-context-review rule was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("plugins/dstack-core/skills/autoplan/SKILL.md:"), `public CLI multi-family failure: autoplan path was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("retry-once"), `public CLI multi-family failure: retry-once rule was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("plugins/dstack-core/skills/ordinary-work/SKILL.md:"), `public CLI multi-family failure: ordinary-work path was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("forbidden-header"), `public CLI multi-family failure: forbidden-header rule was not reported: ${dirtyCli.stderr}`);
    assert.ok(dirtyCli.stderr.includes("unregistered-independent-review"), `public CLI multi-family failure: unregistered-independent-review rule was not reported: ${dirtyCli.stderr}`);
    process.stdout.write("PASS: public CLI clean and multi-family failure controls\n");
    evaluatorTypeControl();
    vendorExclusionControl();
    publicFamilyControls();
    registeredOwnerControls();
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
