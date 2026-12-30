---
name: function-audit-context-analyzer
description: 'Use when asked for audit-context analysis of one function, or to build audit context across codebase before vulnerability hunting. Local write only. Not for vulnerability finding or severity rating.'
disable-model-invocation: true
---

# Function audit context analyzer

Build a line-cited structural dossier of invariants, trust boundaries, assumptions, and callee path behavior for downstream vulnerability hunting without ever naming vulnerabilities, suggesting fixes, writing PoCs, or rating severity (restate any vulnerability/severity wording as the underlying structural fact). Write only the caller-specified file (`single-function` mode) or `audit-context/{functions/*.md,DOSSIER.md}` (`multi-function` mode; delete output files to roll back).

## Line-cited callee-walk method and cold per-function passes

1. Read the target function and walk EVERY path (including early/error returns, conditional checks, and pre-validation loop exits) of readable callees; treat unavailable callees as black boxes (recording inputs sent, assumptions, and unexcluded failure/hostile-return/state/reentrancy outcomes). Apply domain orientation from `references/domain-adaptations.md`.
2. Cite `L<n>` or `L<n>-L<m>` for every structural claim and precondition establisher: write `"nothing found"` when nothing establishes an assumption, `"unclear; need to inspect X"` in `Open questions` instead of hedging (`probably`/`seems to`/`should be`), and quote both sides verbatim on disagreements.
3. `Single-function`: halt with zero writes if function/lines mismatch; otherwise write `## fn in path (Lstart-Lend)`, `Purpose`, `Inputs and assumptions`, `Outputs and effects`, `Block by block` (`What / Why here / Assumes / Establishes / Depended on by`), `Cross function dependencies`, and `Open questions` separated by `---` (explicitly noting `"No external calls."` rather than omitting empty checks), and return a compact index record.
4. `Multi-function`: confirm readable target (`>1` function), map entry points/actors/persistent state, and analyze each function in isolation before writing `audit-context/functions/<name>.md`: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. List any `not run` functions under uncovered coverage (halting `blocked` if zero workers can run), then assemble `audit-context/DOSSIER.md` (entry points, actors, state, cross-function invariants, `nothing found` assumptions, quoted disagreements, coverage, open questions, and per-function isolation).
