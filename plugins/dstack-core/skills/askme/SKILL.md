---
name: askme
description: 'Use when eliciting intent/scope/referents or gating long/bundled/high-stakes/hard-to-undo work: exhaustive/collaborative/adversarial/grill/gate/batch/interview/proposal/pairing. Grill me and grill batches select evidence-backed, chat-only grill mode. Not for scanning a stated request: use clarify. Not for one fork by default: use decide.'
---

# Ask me

Elicit intent, scope, referents, and load-bearing forks before implementation. Answers never authorize implementation; silence, timeout, or skip leaves a question open. Not for passive ambiguity scans (`clarify`) or single-fork execution (`decide`) unless an explicit `askme` mode is selected.

## Mode selection

Explicit `mode:<name>` wins (`mode:scan` refuses and points to `clarify`; conflicting explicit modes trigger one mode-selector question). Standing ask-before-deciding instructions select `pairing`. Otherwise match the operative request:

| Signal | Mode |
|---|---|
| "grill me", "grill batches", grill requirements/assumptions | `grill` (evidence-backed, chat-only, zero file writes) |
| "poke holes", "stress-test", unqualified "grill" | `adversarial` (one fork at a time, parents first) |
| "batch ask me", neutral multi-fork design tree | `batch` |
| "help me refine", "walk through with me", "share tips" | `collaborative` (two-way counter-tip exchange; no hypothesis block) |
| Exhaustive questioning requested | `exhaustive` |
| "interview me", "define requirements" | `interview` (writes approved `DECISION-LOG.md` or named path only after explicit row approval) |
| Material dropped with no formed ask | `proposal` (read all data, state one grounded intent + next-step sketch, confirm/adjust; stop if data is too thin) |
| Bundled/high-stakes/ambiguous-referent instruction | `gate` (paraphrase against context; silent pass if resolved, else ask 1 question and hold work) |
| Default underspecified discovery | `exhaustive` |

Empty request with no mode: ask for the topic in one line and stop. Direct action requests (`commit`, `do it now`, `unblock`) route to their owning skill in one line.

## Question and frontier discipline

Restate the goal and smallest change before the first question fire (and at terminal summary). Look up codebase, tool, and environment facts directly (using parallel read-only subagents when wide); never ask the user for facts the repository answers, and hold dependent questions while lookups run. Reuse answers already settled in the session unless the user changes them or new evidence conflicts.

Fire questions via `ask_question` (or chat text if unavailable), up to 4 per tool call: full sentence ending in `?`, `<=12`-char header where supported, 2-6 concrete options, `(Recommended)` first with a 1-sentence trade-off description, `multiSelect: true` only for additive subsets (never override checklists), and no explicit "Other" option. In `batch` and `grill`, ask the entire ready frontier at once (parents before children); if >4 questions are ready, put the top 4 by unblocked impact in the tool and the rest in the same message as `**Q<n>: <title>**` blocks with `-> Recommended: <answer>`. Re-fire only unanswered axes on partial replies.

## Mode procedures

1. Verbalized sampling (`exhaustive`, `adversarial`, `batch` before first fire): list weighted intent hypotheses (`[Weight: 0.xx]`) with concrete falsifiers; update survivors when answers falsify a root.
2. `exhaustive`: probe unconventional and architectural edge cases that change decisions across sequential batches of `<=4` questions; synthesize one consolidated direction at close.
3. `adversarial`: challenge one fork at a time with a recommended answer and 1-sentence reason; stop and report on blocking unknowns.
4. `batch`: build a decision tree from surviving hypotheses; recompute the frontier after each full answer set; block only dependents when a fact lookup is unreachable.
5. `grill`: bind scope (split oversized targets and grill branch 1); verify premises against read-only sources (cite corrections, drop false-premise forks); track facts, recommendations, and verbatim user decisions separately with stable fork IDs (`open`, `answered`, `discharged`); challenge each ready fork with a concrete counterexample (labeling hypotheticals explicitly) and a concrete disposition recommendation (favoring fail-fast boundaries and direct breaking cutovers over defensive shims); close only when all material forks are answered or explicitly discharged and facts are resolved, emitting agreed scope, answers, discharges, corrections, and caveats in chat.
6. `pairing`: ask before settling covered forks until the user disengages; group covered questions on answer fatigue before raising the threshold for uncovered choices.
