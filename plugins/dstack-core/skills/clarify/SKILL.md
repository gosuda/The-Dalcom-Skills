---
name: clarify
description: 'Use when the user says "clarify", "what is ambiguous here", or when a prompt or spec reads as under-specified before planning. Not for exploring intent with questions: use askme.'
---

# Clarify

Scan a prompt or spec for ambiguity before planning, settle every repository-derivable fact directly, and ask only the human-owned questions that remain. Read-only chat output; zero file or remote writes.

## Procedure

1. Bind one target: explicit argument -> latest spec/task message -> open context (if none, ask one target question and stop).
2. Paraphrase the instruction (including non-goals) and compare against the target; any mismatch is finding 1.
3. Resolve every codebase, config, or environment question via direct search/read first and record each as `auto` with its basis (failed lookups stay open, never guessed).
4. Classify remaining MECE-deduplicated findings into `auto` (convention settles), `gated` (locked default unless overridden), `manual` (genuine intent fork with non-locking least-irreversible recommendation), or `fyi` (non-blocking note).
5. Emit findings grouped by tier (`manual` last) with `id`, `quote`, `tier`, `recommendation` (`-` for `fyi`), and `basis` (plus fenced `clarify-findings/v1` YAML if requested), list `CONCEPTS.md` term candidates without writing files, and ask only `manual` items (single-select, `<=4` per fire). Re-scan once after answers; report unanswered `manual` IDs or unreadable spans as incomplete.
