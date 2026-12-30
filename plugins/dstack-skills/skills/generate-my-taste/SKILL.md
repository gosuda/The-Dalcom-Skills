---
name: generate-my-taste
description: 'Use when asked to generate a personal taste skill from local evidence. Not for applying an existing taste register, and only for taste skills.'
disable-model-invocation: true
---

# Generate my taste

Synthesize an evidence-grounded `<name>-taste` personal taste skill (`references/anchors.md`, `references/charter.md`, and `SKILL.md` from `assets/SKILL.template.md`) strictly after human `Write draft (Recommended)` approval at a synthesis preview gate. Local-only (write to `<user-skills-dir>/<name>-taste.draft/` on collision; overwrite in place only when updating a user-selected existing `*-taste` skill, touching only those 3 files; zero unresolved placeholders or generic AI openers).

## Evidence scan, 5-anchor qualification, preview gate, and write

1. Resolve target name (asking single-select Q1 only if ambiguous). Scan optional local sources in priority order (recording absent ones `not present`/`not readable` without dumping raw transcripts): harness memory-search tools -> session-history tools -> `~/.claude/projects/**/memory/*.md` + `~/.claude/CLAUDE*.md` -> Claude Code/Codex/Gemini CLI/OpenCode/Amp/Pi/Cursor transcript stores. Extract compact quoted signals for influences, Side A slop, and Side B overkill.
2. Map signals against `references/influence-catalogue.md`: require all 5 criteria per anchor (2+-domain portability, Side A + Side B failure modes, concrete exemplar, neighbor contrast, non-fandom operational rule; map off-catalogue signals that miss any criterion to the nearest qualifying catalogue entry with citation). Halt with zero writes if `<5` anchors qualify.
3. Ask only unresolved forks (`<=3` per ask call, `(Recommended)` first: Q2 scope, Q3 domains, Q4 `multiSelect: true` requiring exact 5 picks from 8-12 ranked candidates with 1 correction prompt on count mismatch, plus 1 post-Q4 fork only if evidence contradicts mode/collision defaults).
4. Present full synthesis preview (frontmatter, evidence quotes, 5-anchor table, Side A/B charters, mode block, output paths, collision policy) and gate on `Write draft (Recommended) | Revise preview | Abort`.
5. On approval, write `references/anchors.md` -> `references/charter.md` -> `SKILL.md` (following `assets/SKILL.template.md`'s 8-section order: frontmatter, posture, modes, two-sided charter, 5 anchors, audit output, anchor output, auto-clarity exception), run an anti-slop/placeholder scan, and report written paths and verification notes.
