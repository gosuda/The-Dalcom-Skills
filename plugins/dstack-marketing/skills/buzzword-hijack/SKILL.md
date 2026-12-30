---
name: buzzword-hijack
description: 'Use when a user wants to choose and execute a bounded positioning move that rides a jargon wave. Not for describing the jargon weather of a domain.'
---

# Buzzword hijack

Position a user-supplied product or message on a named jargon wave without letting buzzwords substitute for facts: every factual assertion must remain true and non-empty when all jargon is stripped. Local file write only (revert/delete rolls back; zero feed scraping, posting, outreach, or remote mutation; stop if the user asked for trend analysis instead of positioning).

## Procedure

1. Validate inputs at the boundary: require user-supplied/source-backed product facts (fail fast if none can be grounded), explicit format (`copy`, `landing page`, or `messaging`), named trending term(s) (ask; never guess), output file path, and target/content consent for channel-facing copy.
2. Partition framing vs truth: list all factual product claims and discard or re-ground any claim that holds only through buzzword ambiguity. Restrict jargon strictly to framing (headline, hook, positioning angle).
3. Draft and cold-strip test: strip every buzzword from the draft and verify every claim stands independently; block file write and report failing claims until fixed. Write the verified local file and report path, format, terms, framing boundary, and standalone factual claims.
