---
name: viral-opportunity-scout
description: 'Use when asked to find distribution opportunities for a template, tool, or artifact. Not for content creation, campaign management, or paid placement.'
disable-model-invocation: true
---

# Viral opportunity scout

Identify and score live, public distribution channels for a supplied artifact in chat using official public docs and web search only (zero social-feed scraping, posting, submissions, paid placements, or file/remote mutations).

## Procedure

1. Require `artifact` text/content (fail fast if missing; optional `target_audience` and `channels` subset of `{community, platform, editorial, aggregator, offline, social}`) and classify type (`tool`, `template`, `snippet`, `library`, `article`, `deck`, `video`, `dataset`, `agent harness`, or `unknown`).
2. Validate candidates across in-scope families: require live public official pages/search proof, activity within 90 days, and open public submission (skip closed/invite-only or dead venues with named reasons; return `non-converged` if zero channels pass).
3. Score validated channels honestly: `reach` (`1-5` with cited authorized source, else `unknown`), `fit` (`1-5` with evidence), `priority` (`reach * fit` when reach is cited, else fit-ranked `provisional`), `entry barrier` (`low`/`medium`/`high` with policy citation), and one-sentence submission rationale. Deliver ranked recommendations, secondary options, skipped families, and explicit separation of proven fit, policy, reach, unknowns, and user decisions.
