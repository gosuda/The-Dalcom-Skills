# Mode evidence

Apply the shared evidence rules in `SKILL.md`, then follow the routed mode below.

## environment

- Required: the transcript or host-specific session store record of each examined session, inspected directly when diagnosing observable agent-environment friction without inventing telemetry.
- Optional: environment context, used only if supplied. Never infer it.
- Friction types: tool-failure, slow-retry, missing-context, state-loss, navigation-overhead, unclear-feedback.
- The ranked friction candidates are the verdict; no separate breakdown is needed. A verdict is a judgment with evidence, never a score.
- No artifact supplied: report "No session artifact supplied." and stop.
- No friction observed: report "No environment friction detected." with zero candidates. Do not fabricate candidates.
- Skill check: add one skill verdict row per skill the session invoked (runs, keep, fix, or unclear, evidence). Count runs from skill invocations in the transcript, never from the agent's own report. Count a `/skill:` token that the user issues as a command even when the harness loaded no body for it. Do not count a token that the user only quotes or asks about. A load that the agent makes on its own adds nothing to the count. When the agent loaded a skill and the transcript holds no countable invocation of it, give that skill a row with zero runs that says so.
- Instruction check: when the same user correction appears in two or more places, record one instruction finding with the correction quoted and each place cited. Count only the user's own turns.
- Setup check: when a tool-failure or slow-retry candidate has a configuration cause (a tool not connected, a failing hook, a missing local command), name the configuration file and the setting as part of the finding.

## workflows

- Required: the history corpus the user authorizes, pinned and recorded before extraction begins. Optional filters: a time window, a topic, a named agent or session identifier. When the source cannot be read, report the exact error and stop. Mine repeated processes by default, preferences when the request asks for preferences, and both in a history-improvement run.
- Repeated processes, worked in this order:
  1. List each repeated process with its supporting instances. A process with fewer than three independent high-confidence success instances is `insufficient` and stops here.
  2. Extract each candidate's recurring steps, inputs, outputs, decision points, and stop conditions.
  3. Search the corpus for instances that contradict any step or decision point. Reconcile revisions where coherent; a structural contradiction ends the candidate.
  4. Replay each survivor on a fresh instance from the corpus and confirm it reproduces the success path. A replay that does not reproduce it ends the candidate as `replay-failed`.
- Each candidate ends in one class: `extracted` (three successes plus a clean replay), `contradicted` (an irreconcilable contradiction), `replay-failed`, or `insufficient` (fewer than three independent high-confidence successes, or no fresh instance left to replay on).
- Preferences: enumerate the sessions in scope and extract recurring intent patterns, explicit preference statements, tool-use frequencies, and rejected suggestions. Classify every signal as `Automation`, `Prompting`, `Tooling`, `Routing`, or `Escalation`. A preference is high confidence when the user stated it in their own words in two or more places, or once as a standing rule, and no later user turn contradicts it. Every other preference is low confidence and flagged. Tool-use frequencies and rejected suggestions corroborate a user statement and never reach high confidence alone. Exclude a claim seen once with no corroboration, unless the user stated it as a standing rule and no later user turn contradicts it. List the gaps when the synthesis is partial.
- For each `extracted` workflow and each high-confidence preference, name the artifact it supports with its `trigger`, `inputs`, `steps`, and `done criterion`. Weak evidence supports no artifact.
- Nothing found: report zero workflows or zero preferences. Never fabricate a pattern.

## skill-gap

- Required: the task description, or the examined sessions, and the installed skill catalog read at runtime through the host harness. An ambiguous task gets a clarifying question before the search. A catalog that cannot be read stops the run with that blocker; never judge coverage from memory.
- Pull the core action and the domain out of each task. Match on that pair, never on surface wording.
- Search the catalog exhaustively, with broad and narrow phrasings of the task. Record the search strategy and the matching set it produced. A gap declared after one literal search is a false gap.
- Each task ends in one verdict:
  - `owned`: name the best-matching skill, quote its trigger sentence, and give the rationale. When several skills match equally well, name all of them with their trigger sentences, report the overlap, and leave the choice to the user.
  - `near-duplicate`: the closest skill covers a neighboring job. Never fork it or stretch its scope; write the brief below and record the overlap.
  - `gap`: write a missing-skill brief with the task description, the search strategy and why it found no match, and the trigger predicate a new skill would need.
- Naming the owner or writing the brief ends the check. Never invoke the matched skill, never route the user onward to it, never invent behavior a skill does not have, and never widen a skill's scope to force a fit.
- Over sessions: check every extracted workflow and each task the sessions show running with no skill. For each `owned` task, read the invocation record. It is a trigger finding against the skill's description only when that skill is the single owner, the model may invoke it, it did not run, and nothing shows the user or the agent chose to skip it. Cite each missed instance, never count an instance where the skill ran, and record an unknown invocation status as a gap. A `gap` verdict on an `extracted` workflow is what earns a new skill.

## engineering

- Required: the period, resolved to explicit start and end dates. No period means no gathering and no file.
- Primary sources: the local repository for commits, pull requests, and CI runs; connected trackers for issues and tickets; repository review logs over tracker-exported review data. A secondary source covering the same activity is cited as corroboration only.
- Breakdowns per team or contributor: commit count, PR count, review participation, issue resolution, CI pass or fail rate, plus reverted commits and 48-hour follow-up fix clusters as rework hotspots, each with its source attribution.
- Habits carry evidence citations; inferences are labeled as inferences.
- Every unreachable source is a named gap with its reason, and every finding it would have supported stays unevidenced.

## learning

- Required: the milestone definition and at least one progress artifact (exercises, notes, project artifacts, session records). Absent or thin evidence stops the run with the gap named.
- Classify each milestone criterion as met, partially met, or unmet, citing the artifact behind the call.
- Gaps state expected versus observed. Strategies and resources are judged effective or not only on the supplied evidence.
- Adjustments say what to continue, change, drop, and add, each with its motivating evidence; if no existing plan exists, build the first one from the milestone and evidence alone.
- The next milestone is specific and measurable with explicit success criteria.
- Conflicting evidence surfaces both readings and asks for the specific clarification. Scope beyond the milestone stops with a recommendation for a separate retro.

## next-cycle

- Required: the cycle objective and the final artifact. Either missing stops the run as blocked.
- Optional, cited when present: QA output, user complaints, screenshots, transcripts, diffs, planning notes.
- Separate working assets (contracts, schemas, tests, services, vocabulary, examples that earned reuse) from misleading progress (scaffolds, panels, abstractions that only looked productive). Failed paths are recorded in the report as negative corpus, not deleted.
- Escalate specifics to the pattern class before writing the lesson; specifics stay as evidence. A lesson that fixes one reported case is reworked or dropped.
- Each anti-pattern names a concrete failure mode and the gate that catches it. Repeated or high-impact failures get hard gates, not advice.
- Vague direction becomes architecture vocabulary a fresh reader can use.
- Ends with an explicit keep, iterate, or restart decision; a restart carries the lessons and leaves the failed code behind.
- Provenance stays in the memo. Shipped artifacts must not describe their development history.
