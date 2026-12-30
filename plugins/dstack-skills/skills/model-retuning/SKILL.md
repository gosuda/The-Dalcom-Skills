---
name: model-retuning
description: 'Use when asked to run /model-retuning to retune a skill corpus for a new model, measurement-first. Static audits are out of scope here.'
disable-model-invocation: true
---

# Model retuning

Retune a local skill corpus (`/model-retuning [target model/symptom] [corpus path=./skills] [bar:<n> consecutive clean runs]`) through single-class, disjoint-ownership surgical commits verified against a pre-registered benchmark bar. Refuse static-only runs without a side-by-side benchmark harness, build selector, repeatable end-to-end task, and run archive; mutate zero tests, credentials, or remotes.

## Archive mining, noise floor, dual-side cold audit, and surgical loop

1. Mine existing disk archives by script first: map observable phase markers (tool calls/files, never prose phrases) and score `task_done` and `process_followed` independently (`blocked -> running -> timeout/halt -> task-done-shortcut -> done -> unclear`). Measure same-commit A/A noise floor under uncontended serial-within-arm, interleaved-across-arm scheduling (discarding contended wall-clock runs).
2. Audit each skill directory from two separate cold agents (one proposing cuts, one defending load-bearing prose; halt as blocked if separate agents cannot spawn): For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Halt the audit if either side ends `not run`.
3. Apply one problem class per pass across a strict disjoint filesystem partition (assigning byte-identical mirrored assets to one exclusive owner and pre-authoring exact string cross-reference tables serially before fan-out; pass context by path + gist, never weaken tests, and preserve intentional human stop-and-ask workflows).
4. Commit each pass atomically (`git revert` ready), re-measure uncontended runs, audit unreached phases, recover parity/over-cut faults explicitly, and stop once the pre-registered bar clears (or report `incomplete` with measured numbers, dead hypotheses, unmeasured paths, and per-side two-axis isolation / `not run`).
