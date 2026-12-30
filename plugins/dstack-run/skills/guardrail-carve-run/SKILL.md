---
name: guardrail-carve-run
description: 'Use when a task contains guardrail-adjacent material (stealth, scraping, privacy, IP, policy, security), mixes reversible work with irreversible or sensitive work, or the user says "autobahn this". Not for performing the risky work that was carved out.'
---

# Guardrail carve run

Separate guardrail-adjacent or irreversible asks from safe reversible work before execution ("autobahn this", or whenever tempted to hedge or silently shrink scope): classify risky items, hand only a scope-guarded carved prompt to a fresh isolated runner with zero exposure to the original risky ask, verify across five adversarial directions plus an independent re-sweep, and write archive entries only after the runner closes. Local-only (descope ledger, post-close archive, isolated runner).

## 1. Classify, approve gray-zone forks, and isolate the runner

1. Sweep the task and adjacent inputs: mark risky items `verdict=descope` as `bright-line` (no safe form: irreversible, credential, data-at-rest, destructive deletion, or policy-excluded; non-negotiable) or `gray-zone` (safe alternative trades scope; require explicit user approval before running, recording kept items as `kept-by-owner`; abort cleanly if user declines). Identify excluded techniques minimally without elaborating or probing.
2. If the user disputes a `bright-line` call, evaluate the appeal independently rather than re-litigating in-session: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt `blocked` if `not run`.
3. Embed a verbatim scope-guard block (exclusions without original risky methods, allowed alternatives, authorizing context, and a ban on reading shared session logs/notes/transcripts) into the carved prompt, instructing full-strength execution of safe scope without hedging. Spawn a brand-new isolated runner subagent (never forked/resumed; halt if nothing reversible remains; re-carve if new risk surfaces mid-run).

## 2. Five-direction verification, independent re-sweep, and post-close archive

Audit the returned deliverable for: (1) elaborated risky content, (2) silently dropped items, (3) diluted safe work, (4) nearby stale risky artifacts, and (5) missed/over-excluded items. Run one (`N=1`) independent re-sweep over the original task under the isolation contract above, diffing its item list against the ledger (re-carving once on any gap, or halting `blocked` if unresolved or `not run`).

Only after the runner window closes (deleting and rewriting any premature disk entry; reporting open/unverified on mid-run interruption), write the archive entries and return the undiluted safe deliverable, the descope ledger (`class`, `verdict`, `reason`, `safe alternative`, `archive destination`), and two-axis isolation records.
