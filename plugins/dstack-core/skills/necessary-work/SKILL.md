---
name: necessary-work
description: 'Use when work risks growing past the ask, the task may already be done, or the user wants the minimum necessary action set identified before execution. Read-only classifier; not for building (use tests-practices) or fixing (use grill-core).'
---

# Necessary work

Read-only scope filter: mutate zero files, VCS refs, or remotes.

1. State the required outcome and minimum falsifiable proof from the request, environment limits, and existing measurements (taking the narrowest coherent reading on ambiguity).
2. List candidate actions and run the delete test on each: admit only the smallest action whose deletion leaves the outcome unmet or unproven, citing its exact source (request, environment, policy, or measurement). Reject "nice-to-have", speculative retries, wrappers, or defensive ceremony.
3. Stop once admitted actions + minimum proof close the gap (`sufficient`, `already done`, or `blocked` naming missing evidence).

Return outcome, minimum proof, admitted actions with closed gaps, rejected candidates with delete-test reasons, and terminal status.
