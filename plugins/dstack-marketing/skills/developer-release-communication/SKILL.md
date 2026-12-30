---
name: developer-release-communication
description: 'Use when writing factual release notes or upgrade notices from a release diff or changelog. Not for promotional copy, commits, releases, or publishing.'
---

# Developer release communication

Author factual release notes in chat strictly from supplied diffs, changelogs, or linked change lists (default audience: integrators; pass finished notes to `developer-social-drafts` for promo copy). Perform zero commits, releases, deployments, or unverified speedup/adoption claims; notes never constitute deployment approval.

## Procedure

1. Require supplied `changes` with source links/lines (stop and ask if absent; never reconstruct from memory); present both readings with an author question if a diff is ambiguous.
2. Classify items into non-empty sections among `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`.
3. Enforce actionable completeness (marking genuinely missing upstream facts `unknown`, never silent):
   - Breaking changes & removals: exact broken callers/surfaces, last-supported version, and verified migration command/config/symbol present in supplied material (hold migration claim `unknown` if target is absent).
   - Deprecations: timeline + replacement. Security: severity + upgrade urgency.
   - Snippets: labeled (`runnable source`, `command`, `illustrative output`, `pseudocode`) and bound to producer + version.
4. Return sectioned notes with per-claim source links and an explicit checked-vs-unknown verification footer.
