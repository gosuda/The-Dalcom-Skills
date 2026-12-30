---
name: explain-concept
description: 'Use when a concept needs making clear rather than practising: explain simply, why does this exist, draw it, or simplify for a beginner. Not for scaffolded practice.'
---

# Explain concept

Explain one concept from one angle in chat (`<=1` screen; `<=15` lines for `origin`). Read-only: write no files or repo state; allow only local reads, one web citation search for `origin`, and transient SVG rendering.

## 1. Select angle

Require the target concept. Use explicit angle (`intuition`, `motivation`, `origin`, `picture`, `contrast`, `simplify`) or infer from phrasing, defaulting to `intuition`, and state the chosen angle upfront:

| Request cue | Angle |
|---|---|
| "what is really going on", "I don't get it", "explain simply" | `intuition` |
| "why does this exist", "what problem does it solve", "why not X" | `motivation` |
| "where did this come from", "who invented it", "what did it replace" | `origin` |
| "draw it", "what does it look like" | `picture` |
| "what is the difference", "when X vs Y" | `contrast` |
| "ELI5", "plain language", "simplify this" | `simplify` |

## 2. Ground claims

Cite `CORPUS.md` anchors when present; otherwise ask once for a grounding source. Mark any unanchored claim `ungrounded` in the same sentence. State prerequisites in one sentence before use; name genuine mutual-definition cycles explicitly instead of faking linear order (a forward preview is not a cycle). Label every snippet (`runnable source`, `command`, `illustrative output`, or `pseudocode`) with its source, marking unexecuted snippets `unrun`, never `verified`.

## 3. Execute chosen angle

- `intuition`: one analogy from something the learner already knows, minimal concrete example, and one takeaway sentence. Before revealing why the key step works, ask "why do you think the next step is done this way?" and wait. Afterward ask for a restatement in their own words; if missing, re-analogize once, then stop with done condition unmet rather than claiming completion.
- `motivation`: prior approach, exact failure mode, what this buys, and what it costs (no history).
- `origin`: who, when, what it displaced, plus one primary citation via `references/ORIGIN-SEARCH.md` (`<=3` candidate rows; write nothing until accepted; report absence if none exists, or mark model-only fallback `unverified` if all declined).
- `picture`: one high-contrast diagram (`nomnoml` for structure/flow, `D2` for architecture). Require exit code `0` before embedding SVG with alt text and caption; retry render once on failure, then fail fast without embedding broken output (or state in one line if the concept has no drawable structure).
- `contrast`: table of separating properties only (at least one actionable consequence) plus one "reach for this when" line per item.
- `simplify`: next reader action first, one beginner-vocabulary gist sentence, one everyday analogy, zero filler; if full simplification distorts technical truth, simplify the nearest accessible layer and state what was omitted.

Close by naming the angle and whether its done condition passed or which step blocked it.
