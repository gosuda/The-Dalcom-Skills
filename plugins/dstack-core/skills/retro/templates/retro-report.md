# Retro report: [<mode>] [<scope>]

Scope: [sessions, history corpus, task, period with start and end dates, milestone, or cycle objective plus final artifact]
Sources consulted: [each source with what it supplied]
Sources unavailable: [each gap with its reason, or "none"]

Keep only the sections of the modes that ran. Delete the rest.

## Environment findings (environment mode only)

Severity-ranked friction candidates. Standing is confirmed, inferred, or unverified.

- [Finding, one line]
  Type: [tool-failure | slow-retry | missing-context | state-loss | navigation-overhead | unclear-feedback]
  Evidence: [verbatim session excerpt]
  Severity: [high | medium | low]
  Standing: [confirmed | inferred | unverified]
  Removed by fix: [friction this elimination removes]

When no friction is observed, this section carries exactly "No environment friction detected." with zero candidates.

Skill verdicts (skill check only; delete otherwise):

| Skill | Runs | Verdict | Evidence |
|---|---|---|---|
| [slug] | [count from invocations in the transcript] | [keep \| fix \| unclear] | [verbatim excerpt or line reference] |

Instruction findings (delete when none):

- [Correction the user repeated, quoted]
  Places: [each session and turn]
  Instruction file: [the file whose scope the correction belongs to]

## Workflows verdict (workflows mode only)

Corpus: [the authorized history, with any filter]

Repeated processes:

- [Process, one line]: [extracted | contradicted | replay-failed | insufficient]
  Instances: [each supporting success]
  Contradictions: [result of the contradiction search]
  Replay: [fresh instance and result]
  Workflow: [steps, inputs, outputs, decision points, stop conditions; extracted only]
  Artifact: [trigger, inputs, steps, done criterion; extracted only]

Preference signals:

- [Signal, one line]: [Automation | Prompting | Tooling | Routing | Escalation] ([session and turn])

Preference profile:

- [Preference, one line]
  Confidence: [high | low]
  Signals: [the signals behind it]
  Artifact: [trigger, inputs, steps, done criterion; high confidence only]
  Gaps: [what the synthesis could not settle, or "none"]

A branch that finds nothing carries exactly "No repeated workflow found." or "No preference found."

## Skill-gap verdict (skill-gap mode only)

Search strategy: [the phrasings tried and the matching set each produced]

| Task | Verdict | Skill and trigger sentence, or brief | Rationale |
|---|---|---|---|
| [task] | [owned \| near-duplicate \| gap] | [slug with its quoted trigger sentence, or the missing-skill brief: task, search, trigger predicate] | [why] |

## Engineering verdict (engineering mode only)

Period: [start date to end date]

Team and contributor breakdowns, each line with its source:

- [Team or contributor]: [commits, PRs, review participation, issue resolution, CI pass or fail rate] (source: [repository | tracker | review logs])

Habits, evidenced versus inferred:

- [Habit, one line]
  Evidence: [commit range, PR link, CI history, or review thread]
  Standing: [confirmed | inferred]

Summary: [one line]

## Learning verdict (learning mode only)

Evidence review, one row per milestone criterion:

- [Criterion]: [met | partially met | unmet]
  Evidence: [cited artifact]

Gap analysis:

- [Gap, one line]
  Expected: [what the milestone required]
  Observed: [what the evidence shows]

Strategy assessment:

- [Strategy or resource]: [effective | ineffective]
  Basis: [evidence]

Adjusted plan:

- Continue: [what, with motivating evidence]
- Change: [what, with motivating evidence]
- Drop: [what, with motivating evidence]
- Add: [what, with motivating evidence]

Next milestone: [specific, measurable goal]
Success criteria: [explicit, checkable criteria]

## Next-cycle verdict (next-cycle mode only)

Working assets: [contracts, schemas, tests, services, vocabulary, examples that earned reuse, each with evidence]

Misleading progress: [scaffolds, panels, abstractions that only looked productive, each with evidence]

Negative corpus: [failed paths recorded as training data, each with the specific reason it failed and when it would be worth trying again]

Lessons, pattern-level, specifics kept as evidence:

- [Lesson as pattern, one line]
  Evidence: [specifics that showed it]

Anti-patterns and gates:

- [Anti-pattern as concrete failure mode]
  Gate: [hard check that catches it, or advice only where no check exists]
  Evidence: [observed failure]

Decision: [keep | iterate | restart, with what carries forward; a restart carries the lessons and leaves the failed code behind]

## Improvements (all modes)

Applied:

- [File]: [the change, one line]
  Finding: [the confirmed pattern behind it]
  Check: [command and result, or "unchecked" with the reason]
  Undo: [the before and after text of the changed region, or "delete the file" for a new file]

Proposed, waiting for the user:

- [Change, one line]: [why it waits: a deletion, a removed or weakened rule, an executable, a wider permission, or outside the local machine]
  Exact change: [the text and its place, or the act and its target]
  Applies when: [the condition under which the change applies]

Recommended, not applied:

- [Change, one line]
  Exact change: [the text and its place, or the act and its target]
  Applies when: [the condition under which the change applies]
  Removes: [the cost or friction]
  Evidence: [the finding and its standing]
  Not applied because: [inferred or unverified, a single instance, report-only, source not writable, or a failed write or check with its output]

"None" under a heading when it is empty. Order each list by severity, then evidence strength.

## Gaps (all modes)

[Unverified items with downgraded priority, unresolvable questions with the specific fact needed, remaining scope outside this pass. "None" only when every finding is confirmed and every source was available.]

## Capture pointers (all modes)

[Learnings recommended to compound. Names the owning skill per pointer; this skill writes none of those surfaces.]
