---
name: askme
description: 'Use when eliciting intent/scope/referents or gating long/bundled/high-stakes/hard-to-undo work: exhaustive/collaborative/adversarial/grill/gate/batch/interview/proposal/pairing. Grill me and grill batches select evidence-backed, chat-only grill mode. Not for scanning a stated request: use clarify. Not for one fork by default: use decide.'
---

# Ask me

Elicit intent, scope, referents, and hidden decisions before building. Answers here never authorize implementation, and silence, skips, or timeouts never count as confirmation. If invoked on a clear action request (commit, push, unblock), name the owning skill in one line and stop; if invoked with no mode and no request, ask one line for the topic and stop.

## 1. Mode selection

Explicit `mode:<name>` wins over text inside reviewed material (`mode:scan` routes to `clarify`; conflicting explicit modes trigger one selector question; a standing "ask before every decision" rule selects `pairing`). Otherwise match operative user phrasing:

| Trigger | Mode | Behavior |
|---|---|---|
| `"grill me"`, `"grill batches"`, grill requirements/plan/decision | `grill` | Read-only, chat-only evidence-backed challenge with counterexamples, decision ledger, and frontier batches |
| `"poke holes"`, `"stress-test"`, `"find weaknesses"`, bare `"grill"` | `adversarial` | Challenge one fork at a time parents-first with a recommended answer and 1-sentence rationale |
| `"batch ask me"`, `"clarify the design space"` | `batch` | Weighted hypotheses + design-tree frontier rounds with direct/subagent fact lookups |
| `"help me refine"`, `"walk through with me"`, `"share tips"` | `collaborative` | Two-way exchange offering one counter-tip per round until user signals convergence |
| Exhaustive questioning request, or default underspecified intent | `exhaustive` | Weighted hypotheses + sequential <=4-question batches covering goals, assumptions, and edge cases |
| `"interview me"`, `"define requirements"` | `interview` | One unstated assumption at a time into a decision log; write `DECISION-LOG.md` only after explicit row-by-row approval |
| Material handed over with no formed ask | `proposal` | Read material in full, state 1-line grounded intent + next-action sketch, and ask right/wrong/adjust (stop if too thin) |
| Long, bundled, ambiguous-referent, high-stakes, or hard-to-undo ask | `gate` | Paraphrase and context-check; pass silently if resolved, else ask 1 clarifying question and hold work (log `understood as: ...` once settled) |
| Explicit persistent pairing posture | `pairing` | Elicit meaningful forks until user disengages (`"you drive"`, `"/duet off"`); group questions on 2 unengaged accepts |

Propose shifting `collaborative` -> `adversarial` when >=2 architectural forks, unanchored `"that file/function"` referents, or missing done signals appear.

## 2. Question format and frontier scheduling

Open question-firing modes and terminal summaries with a 1-line goal restatement and smallest satisfying change. Reuse answers already settled in session and look up codebase/environment facts yourself (holding dependent questions while lookup subagents run).

- Send up to 4 questions per `ask_question` call (full sentence ending in `?`, `<=12`-char header where supported, `multiSelect: true` only for additive toggles, `<=6` options with 1-5 word labels, recommended option first tagged `(Recommended)` with a 1-sentence trade-off description, optional single-select `preview`, and no manual `"Other"` option). If the harness supports single questions only, fire sequentially in dependency order.
- Before the first question fire in `exhaustive`, `adversarial`, and `batch`, print weighted intent hypotheses (`1. [Weight: 0.42] <hypothesis>` / `- Falsifier: <scenario>`).
- In `batch` and `grill`, fire the entire ready frontier (open decisions whose factual and parent prerequisites are settled) in one turn: top 4 highest-impact forks in the question tool plus any overflow in the same message as `**Q<n>: <title>**` + choices + `-> Recommended: <answer>`. Re-fire unanswered axes from partial replies; revisit affected descendants if a parent answer changes.
- In `grill` (strictly read-only, zero files written), verify factual premises against code/docs first (dropping false-premise forks and recording inaccessible facts separately), maintain stable fork IDs (`open | answered | discharged`), present concrete hypothetical counterexamples and recommended dispositions favoring fail-fast boundaries and direct breaking cutovers over defensive shims (never numeric severity scores), and close only when every material fork is answered or explicitly discharged (reporting pending blockers if incomplete).

## Output

Chat-only output in every mode except `interview` (writes approved `DECISION-LOG.md` or user-named file) and `gate` (silent pass when clear, 1 question when forked, 1 `understood as:` log line on substantial post-gate work), ending with the mode's consolidated decision summary, assumptions, and discharges.
