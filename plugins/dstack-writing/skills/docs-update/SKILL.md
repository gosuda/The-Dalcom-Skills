---
name: docs-update
description: 'Use when documentation has drifted from code changes and the user asks to synchronize it. Delivers the fixes as local commits or, when reviewable PR delivery is requested, as a reviewable PR. Not for ADRs, architectural rationale, or writing an isolated document (use docs-writing).'
disable-model-invocation: true
---

# Docs update

Reconcile documentation with user-facing code changes and deliver local feature-branch commits (default) or a reviewable PR (only when explicitly requested). Route single new pages to `docs-writing` and read-only drift checks to `drift-detect`; ADRs are out of scope.

## 1. Validate branch, mode, and user-facing diff

- Delivery mode: `local commit` (zero push/PR) or `reviewable PR` (load `references/routine-writes.md`; if target PR already merged, apply `After a merge` only for remaining verified drift).
- Never commit on base/default branch: in local mode on base branch, stop before editing and name the feature branch to create. Verify docs repo path/remote upfront without guessing.
- Filter commits (given range, ahead of base, or last 24h) to user-facing changes (features, breaking cuts, APIs, behavior, removals, config, CLI flags, env vars); drop pure refactors/tests/typos/internal chores (keep when borderline). If zero user-facing commits remain, report excluded commits and stop.

## 2. Map Diataxis coverage, producers, and claim classes

Detect docs platform/style (Mintlify, Docusaurus, GitBook, Fumadocs, or Markdown) and trace every changed public surface to its code owner, example producers, maintained diagrams, and Diataxis pages (`reference`, `how-to`, `tutorial`, `explanation`).
- Verify examples against actual code/test/command producers and current revision (running folded setup); label uncheckable examples `unverified`.
- Delete obsolete/broken docs cleanly when code removed a surface with a known replacement; when removed with no replacement shown, route deletion through `Ask` and never invent replacement flags or APIs.
- Classify claims before editing: update `current truth` only; leave `compatibility floors` untouched unless the diff changed the floor; leave dated `historical claims` untouched as history.

## 3. Classify and apply edits

- `Auto`: diff-proven paths, counts, table rows, commands, flags, trees, stale links, cross-doc factual sync, clearly completed `TODOS` entries. Apply directly in project voice.
- `Ask`: narrative/positioning, rationale, security model, adding/deleting sections, `>10`-line rewrites, ambiguous claims, `VERSION` bumps (recommend `skip` for docs-only), or `CHANGELOG` uncertainties. Present one recommendation + `skip`; apply only approved edits.
- Protect `CHANGELOG`: read in full, use narrow exact-match edits preserving order/entries (drop risky edits), and ensure touched entries state `>=2` of changed fact, user effect, and command/flag/link.
- Secret/PII scan: strip tokens, keys, private hosts, and non-attribution PII before staging; exclude and flag any file where redaction distorts meaning.

## 4. Commit and deliver

If zero files changed, report docs current and stop. Otherwise stage modified doc paths explicitly per repo, linking each update to its repo-qualified source commit hash/URL.
- `local commit`: leave unpushed commits on the feature branch.
- `reviewable PR`: follow `references/routine-writes.md`, verify non-protected feature head branch, push, open one PR per docs repo without merging, read back PR metadata/files, and return coverage map, per-file status (`Updated`, `Current`, `Polished`, `Skipped`, `Blocked`), and commit/PR refs.
