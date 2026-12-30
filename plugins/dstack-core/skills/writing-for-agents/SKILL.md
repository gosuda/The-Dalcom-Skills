---
name: writing-for-agents
description: 'Use when creating or editing a skill (its SKILL.md, directory, contents, or routing), writing skills, authoring or restructuring another agent-consumed document such as an AGENTS.md, CLAUDE.md, or rules file, or deciding a skill split-or-monolith disclosure question. Not for prose style: use unslop. Not for folding or deduplicating a skill tree: use dedup-skills.'
---

# Writing for agents

Author or reshape `SKILL.md` directories, `AGENTS.md`/`CLAUDE.md` files, and pointer-reached agent docs so a cold agent executes the exact intended process with minimal token load, or settle a skill split-vs-monolith disclosure decision. Local reversible writes to the target artifact and required repo registration/attribution surfaces only; prose-only polish routes to `unslop` and tree-wide deduplication to `dedup-skills`.

## Core authoring rules

1. Read full target and classify shape (`document reshape`, `skill build` via `references/authoring-procedure.md`, or read-only `disclosure decision`; load `references/authoring-levers.md` for deeper theory and `references/skill-mechanics.md` for invocation/routing). Honor completed-task slug bounds (one-skill proposals awaiting approval), exact byte-preservation regions/obligation maps on ports/renames, and trigger/route/YAML preservation + cold read-only review on description-tightening runs.
2. Hierarchy & pointers: keep ordered primary steps inline, co-locate each concept's rules and caveats under one heading, and disclose branch-specific reference catalogs behind sharp trigger-first pointers (one trigger per branch, zero identity repetition).
3. Finish lines, tokens, & single-home pruning: end every step on a concrete verifiable completion condition; anchor behavior with compact pretraining tokens and positive directives; keep one authoritative home per fact, deleting no-op default instructions, ceremonial tables, and prose already enforced by a verified failing lint/type/test check while preserving operational/security invariants and mapping inbound links/anchors/commands before moving or cutting any heading.
4. Standalone skills & split-vs-monolith: every document restates its own authority, execution, and proof invariants (documenting peer handoff triggers, constraints, authority, and failure handling explicitly). Choose model-invoked descriptions only when agent/peer discovery justifies permanent context load; otherwise set `disable-model-invocation: true` (`references/skill-mechanics.md`). Separate description triggering bugs from file-split disclosure; default to a monolith and split only along real invocation branches when instrumented evals show token/reliability gains, returning diagnosis, verdict, axis/pruning notes, and eval plan.
