#!/usr/bin/env node
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  chmodSync,
  existsSync,
  lstatSync,
  mkdirSync,
  readFileSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { loadCatalog, skillRows } from "./plugin-surfaces.mjs";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));

const routineWrites = "plugins/dstack-core/skills/commit-push-pr/references/routine-writes.md";

const hostedSkills = [
  "core/skills/autodecide",
  "core/skills/autopilot",
  "core/skills/autowatch",
  "core/skills/ci-fix",
  "core/skills/grill-core",
  "core/skills/parallel-reviews",
  "core/skills/resolve",
  "core/skills/resolve-merge-conflicts",
  "core/skills/resolve-pr-comments",
  "core/skills/review-fix-loop",
  "core/skills/subagent-driven",
  "core/skills/unblock",
  "core/skills/wayfinder",
  "git/skills/atomic-issues-and-prs",
  "git/skills/automaintain",
  "git/skills/commit-push-current-branch",
  "git/skills/gate-and-merge",
  "git/skills/git-branchless",
  "git/skills/modernize",
  "git/skills/triage",
  "git/skills/watch-and-repair-pr",
  "run/skills/feedback-sweep",
  "run/skills/figure-it-out",
  "run/skills/implement-spec",
  "writing/skills/docs-update",
];

const PAIRS = [
  ...hostedSkills.map((skill) => [routineWrites, `plugins/dstack-${skill}/references/routine-writes.md`]),
  [
    "plugins/dstack-core/skills/resolve/references/stack-intake.md",
    "plugins/dstack-core/skills/resolve-pr-comments/references/stack-intake.md",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/get-pr-comments",
    "plugins/dstack-git/skills/gate-and-merge/scripts/get-pr-comments",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/get-thread-for-comment",
    "plugins/dstack-git/skills/gate-and-merge/scripts/get-thread-for-comment",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/reply-to-pr-thread",
    "plugins/dstack-git/skills/gate-and-merge/scripts/reply-to-pr-thread",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/resolve-pr-thread",
    "plugins/dstack-git/skills/gate-and-merge/scripts/resolve-pr-thread",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py",
    "plugins/dstack-git/skills/gate-and-merge/scripts/gitlab-mr.py",
  ],
  ...["autowatch", "ci-fix", "resolve", "resolve-merge-conflicts", "resolve-pr-comments", "review-fix-loop"].map((slug) => [
    "plugins/dstack-core/skills/grill-core/scripts/list-pr-targets.py",
    `plugins/dstack-core/skills/${slug}/scripts/list-pr-targets.py`,
  ]),
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_branch_ci.py",
    "plugins/dstack-core/skills/autowatch/scripts/inspect_branch_ci.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_branch_ci.py",
    "plugins/dstack-core/skills/review-fix-loop/scripts/inspect_branch_ci.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_pr_checks.py",
    "plugins/dstack-git/skills/watch-and-repair-pr/scripts/inspect_pr_checks.py",
  ],

  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-core/skills/audit-project/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-core/skills/commit-push-pr/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-core/skills/grill-core/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-core/skills/review-fix-loop/scripts/inspect_mr_checks.py",
  ],

  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-git/skills/modernize/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-git/skills/watch-and-repair-pr/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-git/skills/gate-and-merge/scripts/inspect_mr_checks.py",
  ],

  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-run/skills/implement-spec/scripts/inspect_mr_checks.py",
  ],
  [
    "plugins/dstack-core/skills/ci-fix/scripts/inspect_mr_checks.py",
    "plugins/dstack-infra/skills/ci-cd/scripts/inspect_mr_checks.py",
  ],

  [
    "plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py",
    "plugins/dstack-core/skills/reviews/scripts/gitlab-mr.py",
  ],
  [
    "plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py",
    "plugins/dstack-core/skills/parallel-reviews/scripts/gitlab-mr.py",
  ],
  [
    "plugins/dstack-core/skills/autowatch/scripts/provider_pacing.py",
    "plugins/dstack-core/skills/parallel-reviews/scripts/provider_pacing.py",
  ],
  [
    "plugins/dstack-core/skills/autowatch/scripts/provider_pacing.py",
    "plugins/dstack-git/skills/automaintain/scripts/provider_pacing.py",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/zero-copy-and-allocation.md",
    "plugins/dstack-performance/skills/optimize/references/zero-copy-and-allocation.md",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/zero-copy-and-allocation.md",
    "plugins/dstack-performance/skills/fastopt/references/zero-copy-and-allocation.md",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/simd-vectorization.md",
    "plugins/dstack-performance/skills/optimize/references/simd-vectorization.md",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/simd-vectorization.md",
    "plugins/dstack-performance/skills/fastopt/references/simd-vectorization.md",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/concurrency-design.md",
    "plugins/dstack-performance/skills/optimize/references/concurrency-design.md",
  ],
  [
    "plugins/dstack-performance/skills/optimize-extremely/references/concurrency-design.md",
    "plugins/dstack-performance/skills/fastopt/references/concurrency-design.md",
  ],
  [
    "plugins/dstack-core/skills/autopilot/references/drift.md",
    "plugins/dstack-core/skills/autowatch/references/drift.md",
  ],
  [
    "plugins/dstack-core/skills/autopilot/references/assumption-failure.md",
    "plugins/dstack-core/skills/subagent-driven/references/assumption-failure.md",
  ],
];

const CANONICAL_SOURCES = new Set(PAIRS.map(([src]) => src));

function usage() {
  process.stderr.write(
    "usage: node scripts/sync-knowledge-copies.mjs [--check]\n",
  );
  process.exit(2);
}

const args = process.argv.slice(2);
const check = args.includes("--check");
if (args.some((a) => a !== "--check")) {
  usage();
}

let wrote = 0;
const drifted = [];
const errors = [];

const baseline = readFileSync(join(ROOT, "system-prompt-baseline.md"), "utf8");
const rules = baseline.match(/^Autonomy: .+$/gm);
if (rules?.length !== 1) throw new Error("Expected one Autonomy line in the baseline");
const [autonomy] = rules;
for (const entry of loadCatalog().entries) {
  for (const slug of skillRows(entry)) {
    const rel = `${entry.directory}/skills/${slug}/SKILL.md`;
    const path = join(ROOT, rel);
    if (!lstatSync(path).isFile()) throw new Error(`Expected a regular skill file: ${rel}`);
    const text = readFileSync(path, "utf8");
    const title = /^---(\r?\n)(?:(?!---\r?\n)[^\r\n]*\r?\n)+---\r?\n(?:\r?\n)?# [^\r\n]+\r?\n\r?\n/.exec(text);
    if (!title) {
      errors.push(`${rel}: missing skill title after frontmatter`);
      continue;
    }
    const start = title[0].length;
    const newline = title[1];
    const body = text.slice(start).replace(/^Autonomy: [^\r\n]*\r?\n\r?\n/, "");
    if (/^Autonomy:/m.test(body)) {
      errors.push(`${rel}: misplaced or duplicate Autonomy line`);
      continue;
    }
    const expected = `${text.slice(0, start)}${autonomy}${newline}${newline}${body}`;
    if (expected === text) continue;
    if (check) {
      drifted.push(`${rel} (autonomy)`);
      continue;
    }
    writeFileSync(path, expected);
    wrote += 1;
  }
}

for (const [srcRel, destRel] of PAIRS) {
  if (CANONICAL_SOURCES.has(destRel)) {
    errors.push(destRel + " cannot overwrite canonical source");
    continue;
  }
  const src = join(ROOT, srcRel);
  const dest = join(ROOT, destRel);
  let srcBuf;
  let srcStat;
  try {
    srcBuf = readFileSync(src);
    srcStat = statSync(src);
  } catch (e) {
    errors.push(srcRel + " unreadable: " + e.message);
    continue;
  }
  let destBuf = null;
  let destStat = null;
  if (existsSync(dest)) {
    try {
      destBuf = readFileSync(dest);
      destStat = statSync(dest);
    } catch (e) {
      errors.push(destRel + " unreadable: " + e.message);
      continue;
    }
  }

  const srcExecuteBits = srcStat.mode & 0o111;
  const destExecuteBits = destStat !== null ? destStat.mode & 0o111 : null;

  if (destBuf !== null && destBuf.equals(srcBuf) && destExecuteBits === srcExecuteBits) {
    continue;
  }
  if (check) {
    drifted.push(destRel + (destBuf === null ? " (missing)" : " (differs)"));
    continue;
  }
  mkdirSync(dirname(dest), { recursive: true });
  writeFileSync(dest, srcBuf);
  chmodSync(dest, srcStat.mode & 0o777);
  wrote += 1;
  process.stdout.write("sync-knowledge-copies: wrote " + destRel + "\n");
}

if (errors.length) {
  for (const e of errors) {
    process.stderr.write("sync-knowledge-copies: error " + e + "\n");
  }
  process.exit(1);
}

if (check && drifted.length) {
  for (const d of drifted) {
    process.stderr.write("sync-knowledge-copies: drift " + d + "\n");
  }
  process.stderr.write(
    "sync-knowledge-copies: " + drifted.length + " drifted file(s)\n",
  );
  process.exit(1);
}

if (!check) {
  process.stdout.write(
    "sync-knowledge-copies: " + wrote + " file(s) updated\n",
  );
}
