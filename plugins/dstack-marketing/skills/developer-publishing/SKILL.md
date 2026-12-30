---
name: developer-publishing
description: 'Use when adapting a finished technical draft for Dev.to or Hashnode with correct canonical and metadata handling. Not for account creation, publication, or scheduling.'
disable-model-invocation: true
---

# Developer publishing

Prepare Dev.to (`dev-to`) and Hashnode (`hashnode`) syndication adaptation packs in chat from a finished technical draft without publishing, creating accounts, or altering canonical ownership.

## Procedure

1. Require finished `draft` and its canonical URL (stop and ask if canonical URL is missing; never syndicate an orphan or mutate canonical ownership) plus target venue(s) and optional `metadata`.
2. Map each target against cited current venue docs (Dev.to frontmatter, tag cap, series, cover/description; Hashnode settings, tags, series, custom domain), marking undocumented settings `venue default unknown` with the open question rather than guessing.
3. Document every per-venue format/trim change with its rationale and verify factual/code/title/tag parity across all packs.
