---
name: trace-forensics
description: 'Use when one failed or slow request must be explained by ordering its spans, logs, and events across services. Not for adding telemetry to services: use observability. Not for diagnosing a live process from debugger or profiler state.'
---

# Trace forensics

Reconstruct one failed or slow distributed request across services from recorded spans, logs, and events into a cited timeline pinpointing the first divergence and its validated code/trace boundary without editing source or restarting services. Require an exact current-turn preview + explicit human approval before querying any hosted trace/log backend, inspecting shared processes, or sending live reproducing requests.

## Five-step cross-service timeline and boundary proof

1. Bind single request identifier (trace ID, request ID, or unique `route + timestamp + outcome`; halt if ambiguous), timezone-qualified `[start, end]` window, and expected service path.
2. Collect minimal window-scoped spans/logs/events from local exports (`rg`/`jq`) or preview-approved backend queries, marking every expected/discovered service `covered` (with query, source, export path) or `gap` (never fabricating spans).
3. Sort timestamps per service and join cross-service hops via propagated trace/span/request/queue IDs, flagging every ID drop, rewrite, or missing-span gap (halting `blocked` if unjoinable).
4. Pinpoint the earliest chronological divergence (`timestamp`, `IDs`, `expected` vs `observed` order/duration/status/payload) before analyzing downstream cascade effects.
5. Validate the divergence boundary against local `file:symbol:line` (handler, client, propagation, timeout, retry, queue) or an approved fresh trace (revising claims when code contradicts them; halting `blocked` if two boundaries fit equally), and return the correlated timeline, first divergence, `file:symbol:line` boundary, queries/artifacts, gaps, and repair owner.
