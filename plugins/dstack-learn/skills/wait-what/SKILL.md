---
name: wait-what
description: 'Use when the user says "wait, what", "the explanation is unclear", "say that again", rejects an explanation or framing, or asks to restate the last response in plain language. Not for tasks that require source or remote-system changes.'
---

# Wait, what

Re-pitch the immediately preceding assistant explanation in plain chat prose when it failed to land. Keep the exact claim and conclusions intact without softening or simplifying the truth, and write nothing to disk.

## 1. Ground context

Target the last assistant message before the trigger (if none exists, stop and say there is nothing to restate; if the user points ambiguously at part of a long reply, ask which part; bare "wait, what" targets the whole message). Read `CONTEXT.md` (or the per-context `CONTEXT.md` via `CONTEXT-MAP.md`), else use existing code identifiers.

## 2. Re-pitch by trigger shape

| Trigger cue | Fault | Action |
|---|---|---|
| "Wait, what" / "say that again" | Assumed unstated frame | Lead with 1-2 sentences of missing frame, then state the exact claim |
| "Unclear" / "context omitted" | Skipped definitions, causal links, or steps | Rebuild from scratch with missing prerequisites inline |
| "Restate in plain language" | Jargon or verbosity | Compress to direct language with zero added claims or opinions |

Write ISO 24495-1 plain English: short sentences, active voice, direct address, project ubiquitous language, conclusion upfront, zero meta-apologies or references to the failed attempt, and no file paths/symbols/regexes unless required to act or requested.

## 3. Hard stops

- Non-convergence: after one re-pitch, if the user still does not follow, stop and report `non-converged` (do not try a third restatement).
- Taste veto: drop rejected framing immediately without defending it.
- Full prerequisite gap: state the boundary and offer a separate explanation rather than ballooning into a tutorial.
