---
name: docs-practices
description: 'Use when deciding whether a durable document, ADR, plan, or spec is needed, checking its invariant quality, scope, and naming, extracting lasting contracts or ADRs from work, or checking active contracts and ADRs bidirectionally against code. Not for drafting prose or restructuring agent-consumed documents.'
---

# Docs practices

Judge whether a durable invariant record is earned, enforce semantic naming and valid links, extract lasting cross-boundary contracts or ADRs, and verify active contracts/ADRs bidirectionally against code. Read-only and `NO-OP` by default; edits require explicit authorization (whole-file deletion requires separate file-set approval).

## 1. Invariant admission and semantic naming

Keep a durable record only for a material generalized invariant future editors must obey, with explicit scope, enforcement mechanism, and independent/adversarial proof (rejecting incident diaries, one-off notes, status logs, snapshot/mock-echo pins, and prose that duplicates code/config or reader guides). Reuse or link an existing home (`docs/decisions/`, `docs/adr/`, etc.) before creating a file.

Replace opaque human-facing filenames, headings, phases, and labels (`A0`, `DEL1`, `ENG-01`, bare codes, date/Roman prefixes) with short semantic names, preserving numbered steps, legal notices, quoted evidence, and fixed external standard IDs. Build a full inbound/outbound link map before renaming, repair any broken link, and stop on uncertain ownership without weakening checks.

## 2. Contract extraction and bidirectional code verification

Admit extracted contracts/ADRs only for lasting cross-boundary guarantees (protocol, security, source of truth, lifecycle, atomicity, recovery) or non-obvious trade-offs, recording boundary, canonical owner, consumers, guarantee, enforcement path, and evidence. Check both directions:
- Docs -> code: ignore superseded ADRs; trace active guarantees to live code owners, callers, fail-fast enforcement, and tests.
- Code -> docs: flag intentional breaking cutovers that left specs/ADRs stale, duplicate invariants, or dead compatibility shims/tests without rewriting contracts to excuse code bugs. Separate source reads from executed checks.

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Classify each finding as `VIOLATION`, `DRIFT`, `UNVERIFIED`, `CONSISTENT`, or `NO-OP` with exact doc/code/test citations and smallest next step.
