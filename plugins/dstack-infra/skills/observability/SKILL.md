---
name: observability
description: 'Use when adding telemetry, setting up observability, reviewing alerts, instrumenting a production feature as it ships, or adding the telemetry needed to diagnose a production issue that current signals cannot explain. Not for explaining one failed or slow request from existing signals: use trace-forensics. Not for live failures, profiling, or launch runbooks.'
---

# Observability

Instrument named local source files/endpoints with minimal, maintainable structured JSON logs, bounded-cardinality RED/USE metrics, OpenTelemetry traces, SLO-grounded symptom alerts, and failure-mode dashboards (local working-tree edits only, VCS rollback, zero remote mutations; live incident triage and profiling stay out of scope).

## Question-driven signals, cardinality bounds, and local emission proof

1. Confirm target files/runtime and write `2..4` concrete on-call questions (halt if target or questions are undefined; drop every duplicate or unowned signal that answers no question). Default to vendor-neutral OpenTelemetry APIs when no backend is pinned.
2. Wire signals by question:
   - `Structured JSON logs`: stable event name + allowlisted machine fields (`x-request-id`/UUID generated at boundary, propagated across all logs/spans/outbound calls, and echoed on responses; `error` broken invariants, `warn` handled degradation, `info` business events, `debug` off in prod; never interpolate prose strings or log secrets/tokens/passwords/raw PII/full bodies).
   - `Bounded metrics`: RED (rate, errors, p50/p95/p99 duration histograms e.g. `0.05s..5s` on endpoints/deps) and USE (utilization, saturation, errors on queues/pools) using small closed label sets (`method`, route template, `2xx..5xx` `status_class`, provider; never user/request IDs, emails, raw URLs, or error text).
   - `Minimal spans`: init OTel HTTP/gRPC/DB auto-instrumentation before app code with service name, add manual spans only on key internal boundaries, propagate async/queue context, and prefer tail sampling keeping 100% of error traces (noting lost errors if falling back to low-rate head sampling).
   - `Symptom alerts & failure-mode dashboards`: alert solely on user-felt symptoms (error rate, p99 latency, queue age; never raw CPU/disk/restarts) using `page` (act now) vs `ticket` (act this week), runbook link, and SLO/history-justified thresholds (marking thresholds `unjustified` -> `blocked` rather than guessing when data is absent). Map every dashboard panel to a failure mode or on-call question.
3. Run the service or a test locally to verify JSON logs + correlation IDs, metric labels/values, and unbroken end-to-end spans (fixing instrumentation bugs on failure; marking `blocked` with telemetry unverified if local execution is unavailable), then return modified files, on-call questions, alerts, and check results (`done` vs `blocked`).
