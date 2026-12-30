---
name: dedup-skills
description: 'Use when asked to deduplicate a skill tree, fold overlapping skills, or cut the skill count: analyze, gate per family, then fold. Not for prompt-doctrine cascades: use cascade-dedup.'
disable-model-invocation: true
---

# Dedup skills

Shrink a skill tree (default `plugins/*` + full `licenses/NOTICE` read) across three strict phases: (1) analyze and write a fold ledger with an independent second family map, (2) obtain per-family human `approved|struck` decisions, and (3) fold approved families one atomic commit per family (`Fold <members> into <survivor>`, zero alias stubs/redirects, zero remote writes). Never loosen fold criteria to meet an optional reduction floor (`100*(n-r) >= p*n` vs `> p*n` measured exactly against baseline `n`).

## Single-parameter family test, cold second map, and atomic fold

1. Group skills only when one procedure with a single parameter/mode added serves every member, evidenced by `Not for <x>: use <y>` pointer components, parameter slugs (`from-<seat>-perspective`, `watch-<mode>`), or mode-word variants (rejecting multi-step job chains in 1 line). Pick the most general slug as survivor and write `Projected remaining: <n>` (noting any floor shortfall) plus `## Family <name>` sections (survivor, members, `Vendored:` notices, absorbed steps, dropped steps, inbound route rewrites, and rejections).
2. Re-derive the family map independently before gating: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Reconcile additions/splits/rejections visibly into the ledger header; if `not run`, block the approval gate until the human explicitly accepts the gap.
3. Stop and ask one approve/strike question per family (`Decision: approved|struck`), mutating zero skill files during gating.
4. On explicit fold command for approved families: re-read live inbound routes (re-deriving after edits so zero dangling or disabled targets remain), move required scripts/references/assets and license attributions into the survivor, update `SKILL.md` frontmatter/modes within description caps, delete member directories, update `CHANGELOG.md` retired-skill table, re-render surfaces, pass all repo checks (fixing or `git revert` + `Decision: struck` on failure), and report remaining count, exact percent removed, route-check output, and open/struck families.
