---
name: marketing-decision-map
description: 'Use when a marketing initiative is too broad for a brief and needs its decisions charted before action. Not for executing the selected strategy or tracking tasks.'
---

# Marketing decision map

Structure an ambiguous marketing initiative into an evidence-sorted decision map (never a task tracker or campaign schedule). Read-only in chat unless `output_path` is explicitly supplied; touch zero credentials, outreach, or remote state.

## Procedure

1. Require `initiative` and observable `destination` (stop and ask if destination is missing; stop and surface any material conflict in supplied `context` rather than assuming).
2. Partition knowledge across relevant lenses (`outcome`, `market`, `audience`, `problem`, `value`, `position`, `journey`, `channel`, `expression`, `economics`, `measurement`, `risk`, naming used vs skipped lenses) into five mutually exclusive buckets: `Confirmed decisions` (explicitly user-confirmed + basis), `Current frontier` (answerable now), `Blocked questions` (named prerequisite), `Fog` (currently unknowable), and `Out of scope`.
3. In `chart` mode, stop at the frontier without resolving consequential choices; in `continue` mode, evaluate and recommend exactly one frontier decision and record it only after explicit user confirmation.
