---
name: watch-for-structured
description: 'Use when the user wants to classify a target state and page an on-call API when triggered. Not for read-only anomaly watching without paging: use watch-for.'
disable-model-invocation: true
---

# Watch for structured

Take a single read-only snapshot of a named target, classify it into one severity level, and send an on-call page only on explicit human invocation after previewing target and consequence. Continuous non-paging polling belongs to `watch-for`.

## Single-snapshot evaluation and paging

Require all five inputs upfront: `watch target`, `severity rules`, `routing table`, `on-call policy`, and `paging API endpoint`.
1. Read target state once (if unreachable, report target + error, leave severity unclassified, and send no page).
2. Match against `severity rules` into exactly one level (if zero or multiple levels match, flag all candidates and send no page).
3. Resolve `routing table` destinations (if absent, flag `missing-route` and send no page).
4. If `on-call policy` requires paging, preview destination/consequence, verify `paging API endpoint` reachability, send payload (severity, target, summary, routes) once without automatic retry, and record confirmation or `page-failed` / `page-rejected`.
5. Always emit the structured report: target identity, observed snapshot, severity, routes, disposition (`paged`, `escalated`, `acknowledged`, `not-applicable`, `page-failed`, or `page-rejected`), observation timestamp, and paging confirmation timestamp.
