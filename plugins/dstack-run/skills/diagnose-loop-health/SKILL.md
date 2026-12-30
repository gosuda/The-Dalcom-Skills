---
name: diagnose-loop-health
description: 'Use when a configured loop misbehaves, produces unexpected results, or its setup soundness is questioned. Not for tasks that require source or remote-system changes, not for loop design.'
---

# Diagnose loop health

Inspect a named loop directory strictly read-only, classify health severity, and list up to three highest-impact remediations. Never infer or create a missing directory, mutate files/VCS/remotes/credentials, or swallow read/parse errors.

## Inspection and severity ladder

1. Require an explicit loop directory path from the caller (stop and ask if omitted; if the directory does not exist, classify `blocked` with exit code `2` and stop).
2. Read the four loop definition files without writing or renaming anything: `charter` (purpose and cadence), `state` (current position), `gate` (thresholds), and `budget` (limits). Record each as present+current, `missing`, `stale` (mismatching declared cadence, gates, or budgets), or unreadable/unparseable (never skipped silently).
3. Classify at the highest matching rung:
   - `blocked` (exit `2`): required `charter` or `state` file is missing, unreadable, or unparseable, or any required file read fails.
   - `warning` (exit `1`): a file is missing or stale while the loop remains runnable.
   - `healthy` (exit `0`): all four files are present and current (zero actions emitted).

Return the report in execution order: directory inspected, read-only bound, per-file status, severity, at most 3 impact-ordered actions naming exact path and class (`charter`, `state`, `gate`, `budget`) when `warning`/`blocked`, and exit code (`0`, `1`, or `2`).
