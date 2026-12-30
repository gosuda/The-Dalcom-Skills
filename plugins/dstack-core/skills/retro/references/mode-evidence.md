# Mode evidence

Apply `SKILL.md` shared evidence rules, then execute the routed mode below without fabricating telemetry, patterns, or scores.

## `environment`

- Input: session transcript(s) or host session-store records (if absent -> `"No session artifact supplied."` and stop; optional supplied env context only, never inferred).
- Rank observed friction (`tool-failure`, `slow-retry`, `missing-context`, `state-loss`, `navigation-overhead`, `unclear-feedback`) with evidence as the verdict (if none -> `"No environment friction detected."` with 0 candidates).
- Mandatory checks: (1) Skill row per invoked/loaded skill (`runs`, `keep|fix|unclear`, evidence; count transcript invocations including user `/skill:` commands even if unloaded, excluding user quotes/questions and autonomous agent loads; agent-only loads get a `0 runs` row); (2) Instruction finding when identical user-turn correction appears `>=2` times (quote + cite turns); (3) Config file + setting named on config-caused `tool-failure`/`slow-retry`.

## `workflows`

- Input: user-authorized pinned history corpus + optional window/topic/agent/session filters (halt on read error). Mine repeated processes by default, preferences when asked, or both on history-improvement runs (report `0` honestly when empty).
- Processes: (1) require `>=3` independent high-confidence successes (else `insufficient`); (2) extract steps/inputs/outputs/forks/stops; (3) reconcile revisions or drop as `contradicted`; (4) replay on a fresh corpus instance (`extracted` on clean replay, `replay-failed` on mismatch, `insufficient` if no fresh instance remains).
- Preferences (`Automation`, `Prompting`, `Tooling`, `Routing`, `Escalation`): high confidence requires `>=2` uncontradicted user-worded statements or `1` uncontradicted standing rule (tool frequency/rejections corroborate only; uncorroborated one-offs excluded; low-confidence flagged). Emit artifact specs (`trigger`, `inputs`, `steps`, `done criterion`) only for `extracted` workflows and high-confidence preferences.

## `skill-gap`

- Input: task description (clarify if ambiguous) or sessions + live runtime-read installed skill catalog (halt if catalog unreadable; never judge from memory).
- Extract `(core action, domain)` and search catalog across broad + narrow phrasings (recording strategy + hits; single literal search != gap). Verdicts (stop after verdict without invoking/routing/stretching skills): `owned` (best skill(s) + verbatim trigger quote + rationale; present ties to user), `near-duplicate` (neighboring skill overlap + missing-skill brief without forking), or `gap` (task, search proof, required trigger predicate).
- Session audit: flag a trigger defect on an `owned` task only when one model-invocable skill owns it, did not run, and wasn't intentionally skipped (unknown run status = gap; `gap` on an `extracted` workflow earns a new skill).

## `engineering`

- Input: explicit resolved start + end dates (missing period -> zero gathering/files).
- Sources: local git/PRs/CI + connected issue trackers + repo review logs (secondary sources corroborate only; unreachable sources become named gaps leaving dependent claims unevidenced). Report per-team/contributor commits, PRs, reviews, issues closed, CI pass/fail, and rework hotspots (reverts + 48h fix clusters) with citations and labeled inferences.

## `learning`

- Input: milestone definition + `>=1` progress artifact (halt naming gap if absent/thin; out-of-scope asks recommend a separate retro; conflicting evidence surfaces both readings and asks).
- Grade each criterion `met`, `partially met`, or `unmet` with artifact citations, expected-vs-observed gaps, evidence-backed `continue/change/drop/add` plan adjustments (or initial plan), and a specific measurable next milestone.

## `next-cycle`

- Input: cycle objective + final artifact (halt `blocked` if either missing; cite optional QA/complaints/screenshots/transcripts/diffs/notes).
- Separate reusable working assets from illusory scaffold progress (retaining failed paths as negative corpus), generalize incidents to pattern classes, bind concrete failure modes to hard gates, translate vague direction into usable architecture vocabulary, keep build-history provenance strictly inside the memo (never in shipped artifacts), and close with `keep`, `iterate`, or `restart`.
