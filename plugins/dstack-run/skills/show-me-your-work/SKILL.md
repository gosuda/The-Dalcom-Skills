---
name: show-me-your-work
description: 'Use when the user invokes it to append a structured decision record to an append-only TSV log, ending with an Attention section for reviewers. Not for an ephemeral visual: use show-me.'
disable-model-invocation: true
---

# Show me your work

Append one validated 11-column TSV record per deliberate unattended decision (choices producing artifacts, code, docs, or non-trivial state changes; skip routine edits) to a project-internal `log_path` and emit an `## Attention` review flag in chat. Local TSV append only; use `show-me` for chat visuals.

## Boundary validation and TSV append

1. Require `log_path` (inside project tree, no default), `session`, and `task` (optional `context`, `reviewer` defaulting to `pending`). Stop if no deliberate decision qualifies.
2. Mint `decision_id` by incrementing `.decision-counter` when present, else UNIX timestamp. Assemble the 11 fields in exact order: `timestamp` (ISO 8601 UTC), `session`, `decision_id`, `context`, `decision`, `rationale`, `alternatives`, `consequences`, `evidence`, `reviewer`, `status` (`pending`).
3. Fail fast before writing: return `validation-failed` if `decision`, `rationale`, or `evidence` is empty or `log_path` escapes the project tree; return `malformed-input` if any field contains a tab or newline.
4. Create `log_path` with header `timestamp\tsession\tdecision_id\tcontext\tdecision\trationale\talternatives\tconsequences\tevidence\treviewer\tstatus` if absent, append the single 11-column TSV row (never Markdown or blank lines; return `log-write-failed` on I/O error), and emit `## Attention` stating `Decision [decision_id] by [session] requires reviewer review.`
