---
name: map-corpus
description: 'Use when the user points to a study-material folder and asks to make it teachable. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Map corpus

Index a study folder into workspace-root `CORPUS.md` without modifying anything inside the corpus folder. Deleting a new `CORPUS.md` or restoring the prior bytes rolls back the run.

## 1. Validate paths at the boundary

Require the corpus directory path (ask once if missing; fail `blocked` if absent) and workspace root. Expand `~`, resolve both to absolute paths, and assert the corpus exists as a directory while output resolves strictly to workspace-root `CORPUS.md` outside the corpus root. On mismatch, write nothing and return `blocked` with both resolved paths.

## 2. Inventory sources and concepts read-only

Recursively read every file under the corpus root as-is (zero conversions or converter suggestions). Record unreadable files with exact observed failure reasons.

For every readable file (`1:1` row count match, corpus-relative paths only, zero absolute paths in rows or citations):
- Record material kind and citable headings (or `reference only`); preserve source example labels (`runnable source`, `command`, `illustrative output`, `pseudocode`) without promoting illustrative excerpts to runnable.
- Extract concepts using the source's canonical term, a one-sentence definition, prerequisites (`Needs:`), and `Source:` anchors (`<rel-path>#<heading-slug>`, or `<rel-path>:<start>-<end>` when headless). Every readable file must either yield concepts or say `reference only`.

## 3. Order prerequisites and write atomically

Produce one flat numbered concept list with prerequisites before dependents (merge co-taught concepts if `>40` entries). Do not fake linear order on true cycles: mark cycles explicitly on both entries, group them around their shared core, or mark `unresolved` if no shared core exists (forward previews are not cycles).

Verify source accounting, concept coverage, relative citation format, and prerequisite ordering before touching disk. On any check failure, leave existing `CORPUS.md` untouched and return `blocked`. Otherwise write workspace-root `CORPUS.md` atomically in exact order (`# Corpus: <name>`, `corpus_root: <abs>`, `mapped: <YYYY-MM-DD>`, `## Sources` table `File | Kind | Cite from`, `## Concepts`, `## Unreadable` or `None`), restoring prior bytes on write error, and report counts.
