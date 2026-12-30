---
name: memories
description: 'Save durable memories from user statements or session history, and audit or clean stale, orphaned, or duplicate memories. Human-only.'
disable-model-invocation: true
---

# Memories

Save evidence-backed durable memories (`save`) or audit and repair `$MEMORY_DIR` (`audit`). `$MEMORY_DIR` must remain untracked by git; fail fast (`blocked`) before any write if git tracks it.

## 1. Resolve store and scripts at the boundary

Resolve `SCRIPTS_DIR` (honoring `MEMORIES_SKILL_SCRIPTS`) and reject control characters, shell metacharacters, or unsafe whitespace. From the target project's `pwd` (never `cd` into `$SCRIPTS_DIR`, so `scripts/encode-memory-path.sh` hashes the target `pwd`), execute `"$SCRIPTS_DIR/resolve-paths.sh" memory_dir` and `"$SCRIPTS_DIR/resolve-paths.sh" session_history_glob` (via `scripts/resolve-paths.sh`). Reject resolver errors or git-tracked `$MEMORY_DIR` (`blocked: MEMORY_DIR is inside version control`).

## 2. Save mode

1. Extract candidates from an explicit user instruction or `"$SCRIPTS_DIR/scan-session.py" "$SESSION_HISTORY_GLOB"` (`scripts/scan-session.py`); fail `blocked` on scanner error or empty match.
2. Filter to turn-verified durable signals (`references/SIGNAL-HEURISTICS.md`), discarding code patterns, fix recipes, git history, ephemeral task state, path-pinned rules, and ungrounded claims (`blocked: no evidence-backed memory candidate` if none survive).
3. Validate schema per `references/MEMORY-FRONTMATTER.md`: `type` in `{feedback, project, user, reference}`, `<type>_<slug>.md` (`[a-z0-9-]`, `<=40` chars), required fields (`**Why:**` and `**How to apply:**` on `feedback`/`project`), and single-line `MEMORY.md` index entry (`<=150` chars).
4. Check near-duplicates in `$MEMORY_DIR`; if matched, require explicit revise-vs-new choice (`blocked: duplicate choice required` otherwise).
5. Show evidence, full draft, target path, and `MEMORY.md` diff; write only after explicit user approval, verify YAML and index read-back, and roll back touched/created files immediately on any partial failure.

## 3. Audit and repair mode

1. Snapshot `$MEMORY_DIR` recursively into timestamped `/tmp` backup before any mutation; fail `blocked` if snapshot fails.
2. Run `"$SCRIPTS_DIR/audit-memory.py" "$MEMORY_DIR" "$SESSION_HISTORY_GLOB"` (`scripts/audit-memory.py`, applying `references/STALENESS-RULES.md`) and keep full JSON output.
3. Report findings by severity (`critical`, `warning`, `informational`) with evidence, session IDs, contradictions, and `session_coverage` (marking missing/incomplete session history `blocked` for freshness rather than guessing). Never auto-redact suspected credentials; report critical finding only.
4. Preview repairs grouped by mechanism (index orphan, drop dangling index line, merge duplicate, fix schema, update/archive/delete stale entry with full file body shown before deletion). Apply only user-confirmed groups, restoring from `/tmp` snapshot on partial error, then rerun `audit-memory.py` and report terminal status (`complete` only on zero critical findings + full session coverage, else `blocked` or `non-converged`).

## References

- `references/MEMORY-FRONTMATTER.md`: schema, filename, body, and `MEMORY.md` index rules.
- `references/SIGNAL-HEURISTICS.md`: transcript signal extraction criteria.
- `references/STALENESS-RULES.md`: contradiction, expiry, and target-existence checks.
