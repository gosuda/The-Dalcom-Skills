---
name: purge-slop-docs
description: 'Use when a human asks to purge stale docs, clean Markdown, or reorder the documentation hierarchy. Not for code debris. This skill edits Markdown prose only.'
---

# Purge slop docs

Strip ceremony, stale claims, duplicate ownership, and opaque codes from project-authored Markdown inside a bounded doc tree while keeping every link and anchor valid. Edits Markdown prose only (excluding code, vendored/generated trees, `do not modify` files, code blocks, quotes, and frontmatter); whole-file deletion requires a separate explicit human yes per exact previewed file set.

## Procedure

1. Bound and map: enumerate project-authored `.md` files and the entry doc, report file count, and map heading anchors, published fragments, inbound/outbound links, and unique obligations before cutting (halt on unbounded/uncertain authorship or unapproved moves that strand published fragments).
2. Classify findings by deterministic test (`references/slop-patterns.md`): `Overstatement`, `Jargon`, `Outdated` (broken path/symbol/flag/command/version), `Redundant`, `Empty ceremony`, `Tautology`, `Stale claim`, `Duplicated ownership`, `Noise`, and `Opaque label` (replacing `A0`, `DEL1`, `ENG-01`, etc. with short semantic names while preserving RFC/CVE/API symbols, legal notices, and numbered steps).
3. Apply `HIGH`-certainty edits only (investigating claims against owning configs/contracts first; leave `MEDIUM`/`LOW` items unedited in the report). Co-locate each concept under one authoritative heading, build a complete link map before mass renames, preview unreferenced all-slop files for separate deletion approval, and verify every affected Markdown link and repo path resolves after each operation (restoring on break or returning `NON-CONVERGED` if repairs loop). Report scope, file count, semantic finding counts, applied vs reported items, approved deletions, link-map checks, and `DONE` / `BLOCKED` / `NON-CONVERGED`.
