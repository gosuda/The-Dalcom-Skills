---
name: plans
description: 'Use when multi-step work needs a structured implementation plan, new or revised, that preserves outcomes and constraints. Not for exploratory framing, executing the work, running tests to learn from results, or closing every implementation decision under mandatory independent review (use plans-thorough).'
---

# Plan

Research, decide, and author a decision-explicit implementation plan without editing product code, running tests, or mutating git/remotes.

## Tier, rules, and staged Goldfish review

Select weight from bounded inline reads (escalating heavier on uncertainty, risk, or open decisions): `direct` (one-pass, zero user forks), `brief` (bounded, `<=1` user fork, zero risk surface), or `durable` (everything else). Reuse and deepen any existing spec/plan in place, separate inspected facts from proposed changes, and state bounded consumers plus required invariants.

Enforce cut-first planning: break and migrate every in-scope caller atomically with zero shims, aliases, or `TODO`/deferred placeholders; specify end-state contracts, invariants, and rejection criteria per unit rather than line-by-line procedural patch scripts; sequence small verifiable units with concrete checks on reusable inputs (UI scope names places, affordances, and connections only); prefer inline output or semantic filenames without coded/date prefixes (splitting oversized plans into linked parts preserving all obligations). Stop blocked on missing goals, unreadable references, invalidated settled decisions, or conflicting requirements.

Before delivering `brief` or `durable` plans (unless review is declined; `direct` records `not run (direct tier)` unless requested), run staged Goldfish review via one isolated reviewer per stage: stage 5 always (verify paths, symbols, signatures, test seams, and file write boundary against live code), preceded by stages 1-4 when new design choices exist (1: YAGNI/reuse zoom-out, 2: plan-only paraphrase comprehension, 3: edge-case/coupling/assumption critic, 4: re-zoom-out on stage 1-3 additions). For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Return the plan, selected tier, confidence, review isolation/status, and tier handoff without executing it.
