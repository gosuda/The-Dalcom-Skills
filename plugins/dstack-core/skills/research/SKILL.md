---
name: research
description: 'Use when researching a named library, framework, SDK, API, or service, or finding a migration guide. Not for codebase-internal research: use explore.'
---

# Research command

Answer a question about a named external library, framework, SDK, API, CLI, or service in one cited Markdown file under the requested path, `docs/research/<slug>.md` (if `docs/research/` exists), or `.outline/research/<slug>.md`. Zero remote/paid mutations; codebase questions route to `explore`. Ask in one line and stop if no subject is named; handle the first subject and confirm the rest when multiple are listed.

## Source ladder and verification

Run inline or via one self-contained background worker. Resolve canonical name and version (`latest stable` from official docs if unpinned), then climb the ladder strictly in order (advancing only on hard failure and logging skipped tiers): Tier 1 Official docs -> Tier 2 API refs / repo docs / source -> Tier 3 RFCs / papers / standards -> Tier 4 Tutorials / blogs -> Tier 5 Issues / forums. In primary-source-only mode, stop at Tier 1-2 (1 retry on unreachable primary source; mark gaps `[Unverified: no primary source available]` without falling back to Tier 3-5, deleting partial files on write failure).

Test load-bearing claims from both supporting and falsifying angles. Cite a URL/path and confidence label on every claim (`Verified` only for Tier 1-2 opened and quoted in this run; `Probable` for unquoted Tier 1-2 or Tier 3-4; `Unverified` for Tier 5 or unreachable sources; `[Speculative: training data only]` for recall). Write subject ID, cited/labeled claims, and open questions with attempted tiers, or return `BLOCKED: <ladder-exhausted | invalid-output | task-dispatch-failed>` with reason.
