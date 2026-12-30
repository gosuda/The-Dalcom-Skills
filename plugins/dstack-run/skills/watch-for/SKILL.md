---
name: watch-for
description: 'Use when monitoring a file, log, endpoint, or artifact for drift or errors, or polling a target until a predicate holds. Modes: watch (default), until. Not for source or remote-system changes.'
---

# Watch for

Observe a bounded local or readable surface strictly read-only in `watch` mode (periodic anomaly judgments until stop condition) or `until` mode (polling until a falsifiable predicate holds, deadline/max-polls expires, or state oscillates). Never mutate targets, restart missing resources, widen scope, or fabricate passing predicates.

## Mode execution

Require `mode` (`watch` default or `until`), target `address`, `interval`, and mode controls (`anomaly criteria` + `stop condition`/tick count for `watch`; falsifiable `completion predicate` + `deadline`/max polls for `until`). Capture one baseline snapshot first.
- `watch`: sample each interval, classify against baseline + criteria as `normal`, `anomalous` (with severity), `error` (unreadable), or `stale` (`stale-data`), emit per-tick judgment (`address`, `timestamp`, classification, delta/error), advance baseline on valid reads, warn if stop condition proves unreachable, and emit final summary (`total ticks`, `anomaly count`, `error count`, final state) on stop.
- `until`: evaluate predicate each poll -> return `predicate-holds` (final state) when true; `blocked` (reason + last state) if target disappears/unreadable or predicate is unparseable/ambiguous; or `non-converged` (last state, poll count, failure class/pattern) on deadline/max-polls or 3-poll state-cycle oscillation.
