---
name: rewrite-clean-v0
description: 'Use when a document or file has been edited piecemeal and needs rewriting as a clean first version, without leftover scaffolding, stale changes, or duplicate notes. Not for re-deriving a code subsystem contract: use breaking-driven.'
---

# Rewrite clean v0

Demolish piecemeal patch sediment, changelog scars, and stale deltas in one existing document and rewrite it from current truth so it reads as a clean v0. Mutate only the single named local file (VCS rollback; delete zero files without separate approval; route code contract re-derivation to `breaking-driven`).

## 1. Snapshot and map obligations before cutting

Require an existing disk file (fail fast with `MISS` if absent; never create a new file). Snapshot full original bytes and map inbound anchors, cross-file dependents, and every unique obligation in cut regions (warnings, prohibitions, conditions, defined terms, required steps). Block any heading rename that breaks an inbound published anchor unless explicitly approved, and report cross-file repairs instead of editing other files.

## 2. Strip sediment and rewrite fresh

Delete scaffolding residue, deprecated branches, process commentary, and historical delta notes (unless the file is a changelog); stop if a required external reference is unreachable rather than preserving unverified pointers. Rewrite directly from present truth: state each point once, unwrap mid-sentence hard line breaks (one paragraph/bullet per source line), keep section/file pointers navigable, and apply explicit unicode-safe edits rather than blind global replacements.

## 3. Verify clean-v0 parity fail-fast

Cold-audit before committing bytes to disk: zero patch/changelog residue, zero invented claims or scope expansion, every mapped obligation preserved once, and every unapproved inbound anchor intact. On any drift, restore the snapshot bytes and report the failed invariant; otherwise write the file and report what was cut vs kept.
