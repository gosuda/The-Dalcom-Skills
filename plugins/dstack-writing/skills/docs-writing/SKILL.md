---
name: docs-writing
description: 'Use when asked to write, restructure, or audit documentation with Diataxis types, or to draft a feature docs page or diagram source. Not for ADRs or architectural rationale.'
---

# Docs writing

Author, restructure, or audit documentation where every page serves exactly one Diataxis job, backed by source evidence and human draft approval before touching disk. Writes stay strictly inside the named repo doc paths (zero remote mutations, installs, builds, or commits unless explicitly authorized). Route post-code resyncs to `sync-docs` or `docs-update`; ADRs are out of scope.

## 1. Validate required inputs at the boundary

Require all of: target repo path/directory (reject out-of-repo or protected paths immediately), intent (`new`, `audit`, `restructure`, `feature`), subject + audience, and format (`Markdown`, `plain text`, `diagram source`), plus feature spec/PRD and implementing code path for `feature` docs. Ask and write nothing while any required input is missing.

## 2. Enforce one Diataxis job per page and section

| Type | Job | Pass predicate |
|---|---|---|
| `Tutorial` | Learning | Guided beginner path with visible output at each step + quick start + next links |
| `How-to` | Goal | Task steps for a capable user with zero backtracking |
| `Reference` | Lookup | Fact findable in `<30s`; every entry lists `name, type, default, description, example` |
| `Explanation` | Understanding | Reader can restate the mechanism accurately |

Split or retitle straddling pages/sections (`blocked` if unsplittable; never relabel to dodge checks). Order prerequisites before dependent steps, give every promised mode (CLI, library API, binding) its own verified first-success path, and cross-link types instead of duplicating reference facts.

## 3. Draft from primary evidence and purge stale sediment

Never copy upstream prose or invent APIs, flags, defaults, or transcripts. Feature docs use `Overview, Prerequisites, Usage, API reference, Configuration, Troubleshooting` sourced strictly from spec + code (flagging spec-vs-code mismatches inline rather than guessing; use `<!-- screenshot: pending -->` when UI capture is unavailable). Delete outdated statements outright instead of annotating temporal decay ("new", "recently", "currently"), and re-ground only current-channel version claims (preserving historical notes, floors, and literal tool outputs).

## 4. Audit hard gates before presenting

Project style guide overrides house defaults; every unmet or unrunnable check blocks completion:
- Structure & clarity: bottom line first, conditions before gated actions, active voice, concrete verbs/paths, jargon defined on first use, zero software anthropomorphism.
- Code & exports: two-way parity between public exports/flags and Reference entries; every block labeled (`runnable source`, `command`, `illustrative output`, `pseudocode`) with language tag; runnable blocks executed only when side effects are authorized (running folded setup and binding producer, revision, and exit result; otherwise marked `unverified`/`blocked`, never `verified`).
- Format & links: sentence-case headings, lowercase filenames, non-empty table cells, descriptive link/alt text, relative links and `#fragments` verified (`unverified` if no resolver).

## 5. Gate write on human approval

Iterate on the audited draft in chat (chat-only requests stop here). Write to target paths only after explicit approval, verify written files on disk, delete partial writes on error, and return per-doc Diataxis type, audit verdict, and saved paths.
