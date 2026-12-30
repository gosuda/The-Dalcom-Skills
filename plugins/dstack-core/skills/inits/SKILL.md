---
name: inits
description: 'Use when onboarding to a repository, capturing costly conventions, constraints, or rationale, or improving AGENTS.md. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Inits

Author or prune one repository `AGENTS.md` containing only grounded, non-derivable prescriptions (`must do`, `must not do`, `must preserve`). Explicit human request only; writes solely the resolved in-repo `AGENTS.md` with pre-write content (or deletion) as rollback and zero remote/credential/deploy actions.

## Procedure

1. Resolve repo root and single target `AGENTS.md` (reject external paths; recommend symlinking `CLAUDE.md -> AGENTS.md` rather than duplicating; keep safety/data-loss/format rules inline at root and personal overrides gitignored).
2. Read existing target and relevant manifests/configs/docs. Admit only non-derivable operational prescriptions backed by inspected file evidence or tagged human-supplied rules; reject repo summaries, file inventories, and commands/settings an agent derives directly from manifests.
3. Prune descriptive, stale, duplicate, or linter/hook/CI-enforced lines (removing prose only where blocking enforcement is demonstrated on a violation) after mapping inbound links/heading anchors from other docs—leaving externally linked headings or sole public-export docs intact and reporting `blocked` rather than widening writes.
4. Write concise condition -> action/prohibition lines (preserving user-requested headings), re-read against the admission gate, run or manifest-verify every named command (marking unrunnable ones unverified), and report target path, evidence files, additions, removals with reasons, and rollback (returning `blocked` on invalid target, zero surviving rules, out-of-scope dependency, or write failure).
