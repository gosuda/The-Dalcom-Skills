# Retro report: [<mode>] [<scope>]

Scope: [sessions, corpus, task, dated period, milestone, or cycle objective + artifact]
Sources consulted: [source -> evidence supplied]
Sources unavailable: [gap + reason, or "none"]

(Include only active mode sections below.)

## Environment findings
- [Finding] | Type: [tool-failure | slow-retry | missing-context | state-loss | navigation-overhead | unclear-feedback] | Severity: [high | medium | low] | Standing: [confirmed | inferred | unverified] | Evidence: [verbatim excerpt] | Removed by fix: [friction removed]
(Or `No environment friction detected.`)

| Skill | Runs | Verdict | Evidence |
|---|---|---|---|
| [slug] | [count] | [keep \| fix \| unclear] | [excerpt/line] |

- Repeated user corrections (if any): "[quote]" | Places: [session/turn] | Target file: [instruction file]

## Workflows verdict
Corpus: [authorized history + filter]
- Process: [summary] -> [extracted | contradicted | replay-failed | insufficient] | Instances: [...] | Contradictions: [...] | Replay: [...] | Workflow/Artifact (extracted only): [trigger, inputs, steps, stop/done]
- Preference signals: [signal] -> [Automation | Prompting | Tooling | Routing | Escalation] ([session/turn])
- Preference profile: [preference] | Confidence: [high | low] | Signals: [...] | Artifact (high only): [...] | Gaps: [...]
(Or `No repeated workflow found.` / `No preference found.`)

## Skill-gap verdict
Search strategy: [queries -> match sets]

| Task | Verdict | Skill + trigger sentence, or missing-skill brief | Rationale |
|---|---|---|---|
| [task] | [owned \| near-duplicate \| gap] | [slug + trigger, or brief: task, search, trigger predicate] | [why] |

## Engineering verdict
Period: [start..end]
- Breakdown: [team/contributor]: [commits, PRs, reviews, issues, CI rate] (source: [repo | tracker | logs])
- Habits: [habit] | Standing: [confirmed | inferred] | Evidence: [commits/PRs/CI]
- Summary: [one line]

## Learning verdict
- Criteria: [criterion] -> [met | partially met | unmet] (Evidence: [artifact])
- Gaps: [gap] | Expected: [...] | Observed: [...]
- Strategy: [resource/method] -> [effective | ineffective] ([basis])
- Plan: Continue / Change / Drop / Add ([evidence]); Next milestone + checkable success criteria.

## Next-cycle verdict
- Working assets: [reusable contracts/schemas/tests + evidence]
- Misleading progress: [ceremonial scaffolds/abstractions + evidence]
- Negative corpus: [failed path + failure cause + retry condition]
- Pattern lessons: [pattern] (Evidence: [...])
- Anti-patterns & gates: [failure mode] -> Gate: [hard check or advice] (Evidence: [...])
- Decision: [keep | iterate | restart + carry-forward]

## Improvements
- Applied: [file]: [change] | Finding: [confirmed pattern] | Check: [cmd + result or unchecked] | Undo: [before/after or delete]
- Proposed (awaiting user): [change] | Reason gated: [deletion | weakened rule | executable | wider permission | off-machine] | Exact change & condition: [...]
- Recommended (not applied): [change] | Exact change & condition: [...] | Removes: [...] | Evidence: [...] | Why unapplied: [...]
("None" where empty; ordered by severity then evidence.)

## Gaps
[Unverified items, unresolved questions + needed fact, out-of-pass scope, or "None".]

## Capture pointers
[Generalized invariants recommended to `compound`, naming owning skill.]
