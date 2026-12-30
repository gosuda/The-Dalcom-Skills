---
name: append-run-log
description: 'Use when a completed agent run must be recorded as durable, queryable evidence. Not for remote, credential, publish, deploy, or irreversible changes.'
disable-model-invocation: true
---

# Append run log

Append one durable JSONL record per finished run to `log_path`, prune expired lines when `retention_window` is given, and update `last_run_pointer_path`. Local-only: zero remote, VCS, credential, or destructive mutations.

## Boundary validation and append procedure

1. Parse and validate all inputs at the trust boundary before opening `log_path` for write: non-empty `run_id`; strict ISO 8601 UTC `started_at` and `ended_at` (`YYYY-MM-DDTHH:mm:ssZ`) with `ended_at >= started_at`; `metrics` as a JSON object sufficient to derive aggregates; and target paths `log_path` and `last_run_pointer_path`. Return `rejected-invalid-input` naming the bad field on any violation, leaving `log_path` untouched.
2. Scan `log_path` (ignoring malformed prior lines without rewriting them); if any parsed line already carries `run_id`, return `rejected-duplicate` with that entry and mutate nothing.
3. Open `log_path` in append-only mode and flush one newline-terminated JSON object (`run_id`, `started_at`, `ended_at`, `metrics`, and `date` = `YYYY-MM-DD` of `ended_at`). Re-append after an interrupted write only if no valid line with `run_id` parses.
4. If `retention_window` (ISO duration or day count) was supplied, delete whole lines whose `date` precedes current UTC date minus the window, keeping surviving lines byte-identical.
5. Write `{"run_id": ..., "ended_at": ...}` to `last_run_pointer_path`. If either path is unwritable, return `blocked` naming the path and unrecorded entry; otherwise return `recorded`, `rejected-duplicate`, or `rejected-invalid-input`.
