---
name: cascade-dedup
description: 'Use when prompt-doctrine is duplicated, drifted, or conflicting across output-style embeds and external harness AGENTS files. Not for editing the canonical baseline itself.'
disable-model-invocation: true
---

# Cascade dedup

Eliminate duplicated or conflicting prompt directives across the six `plugins/dstack-core/output-styles/{axiom-mode,builder,duet,linus,dstack,benchmark}.md` persona prefixes and optional authorized external carriers (`~/.omp/agent/AGENTS.md`, `~/.codex/AGENTS.md`) against `system-prompt-baseline.md` as immutable ground truth (halt and surface any suspect canonical rule rather than editing `system-prompt-baseline.md`). Require explicit current-run user authorization before repairing `benchmark.md` or editing external carriers, and preview consequences before bumping `releaseVersion`.

## Zone invariant, Jaccard classification, and sync verification

1. Each output style splits into a persona strip zone above the second `<role>` tag (`benchmark.md`'s generated preamble has no strip zone) and an invariant tail from the second `<role>` to EOF that must match `system-prompt-baseline.md` byte-for-byte (`diff -q /tmp/canon.md <(tail -c "$(wc -c < /tmp/canon.md)" <style>)`). Repair tail drift with named-file `python3 scripts/sync-baseline.py <abs-style-path>` (touching `benchmark.md` only when authorized).
2. Classify sentences in the 5 hand-authored prefixes (and authorized external carriers internally + vs baseline) using stopword-stripped lowercase token Jaccard: `>=0.65` duplicate -> strip and cite baseline pair; `>=0.45` with opposing modals (`must/never`) -> baseline wins, strip/rewrite conflict; `0.45..0.65` without opposing modals -> keep and flag for human review; persona voice or unique directives -> keep. For authorized external carriers, record backups first, keep harness-specific adaptations inside the top persona `<role>` or `<git>`, `<directives>`, `<code_tools>`, `<thinking>`, run `just sync-carriers` + `just sync-carriers-check` when both are authorized (or align single authorized carrier manually), and restore backups on failure.
3. If any output style changed, patch-bump `releaseVersion` in `catalog/plugins.json` and run `scripts/render-plugin-surfaces.mjs`. Re-verify `6/6` byte-identical tails and `prek run --all-files` (rolling back repo edits via `git checkout -- <files>` without committing on failure), commit repo files atomically (leaving external carriers uncommitted with an explicit review warning), and return 6/6 diff results, cited strips, resolved conflicts, divergence ledger, `prek` status, and `releaseVersion` outcome.
