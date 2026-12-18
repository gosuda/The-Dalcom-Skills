---
name: autoplan
description: 'Use when the user runs /autoplan on a plan or idea. Reviews, amends, and derives purpose-named tasks. Standalone runs stop at a final human approval gate; a run paired with autopilot hands the plan over. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Autoplan

An idea or plan goes in; an amended plan and an appended task ledger come out. Standalone runs stop for human approval. Paired runs hand the plan to autopilot. Nothing here executes, publishes, or reaches the network. All effects are reversible local artifacts, discarded to recover the pre-run state.

## Read the invocation

Free-text arguments are the subject: a plan file path or inline idea.
`/skill:<name>` tokens in the arguments are routing hints; drop them before reading the subject.
`orchestrate`, `continue`, `go`, and `do it now` resume the current run and never restart it.
With no free-text subject, take the first source that yields exactly one candidate: a plan document written or approved in this session, then a plan file path named earlier in this session.
Print `subject: <what> (<how found>)` as the first output line.
When no source yields one, stop before any write with one line: `autoplan needs a plan or idea: pass a path or inline text.`

A paired run is one request that invokes autoplan together with `autopilot`, or that asks autoplan to plan and then execute. For a paired run outside plan mode, use the plan path the user named or, if none, a new `local://<slug>-plan.md`.

## Read-only until approval

If the user reserves writes until plan approval, defer every write, including the plan, ledger, and TODOs. This overrides all write instructions below, even in plan mode and paired runs. Keep the register in chat. Wait for the user's approval before writing or handing off. Leaving plan mode does not grant approval. After approval, follow the artifact rules for the current mode.

## The ledger and task naming

The ledger file carries the task list. Resolve its path once per run and use the first rule that applies: a path the invocation names; a directory for plans, tasks, or working documents that the project instruction file (`AGENTS.md` or `CLAUDE.md`) names, holding `autoplan-ledger.jsonl`; an existing `autoplan-ledger.jsonl` anywhere in the repository; otherwise `tasks/autoplan-ledger.jsonl`. State the resolved path with the plan. Outside plan mode, create the file if missing or append new tasks to the end if it exists. Never overwrite or truncate existing entries. Each run appends only the tasks it produces.

Internally, preserve existing stored ledger `id`, `description`, and `phase` fields and values, and never migrate user records. Each ledger line is a JSON object with `id`, `description`, and `phase` keys. For internal sequencing and tracking, each task ID joins its reviewing phase prefix (`CEO`, `DES`, `DX`, `ENG`) to a zero-padded sequence number within that phase:

| Phase prefix | Internal ledger IDs |
|---|---|
| CEO review | `CEO-01`, `CEO-02`, and so on |
| Design review | `DES-01`, `DES-02`, and so on |
| DX review | `DX-01`, `DX-02`, and so on |
| Engineering review | `ENG-01`, `ENG-02`, and so on |

Sequence numbers continue strictly monotonically from the existing ledger and never collide with prior entries. Before generating any new IDs, inspect `tasks/autoplan-ledger.jsonl` (or the resolved ledger path) directly by reading the file or parsing it with a script to compute the maximum existing sequence number per domain prefix (`CEO`, `DES`, `DX`, `ENG`), never relying on memory or an assumed count. Increment from that observed maximum (starting at `01` only when the prefix has no prior entries or the file is missing). Tasks increment in the order identified. The same plan evaluated the same way against the same ledger produces the same internal IDs. A phase with no tasks leaves its prefix unused.

For human presentation, plans, tasks, headings, and TODOs must use the actual purpose, never phase+counter labels (`CEO-01`, `DES-01`, `DX-01`, `ENG-01`), parenthesized opaque IDs, or decorative coded task prefixes. Always display the semantic description of what the task accomplishes. Genuine fixed external metadata IDs (such as internal ledger fields) remain intact internally, but human labels name the concrete work directly.

## Plan mode

Plan mode makes the repository read-only and leaves the plan file writable. Write the amended plan to the plan file for this session: the path the user named, or a new `local://<slug>-plan.md` where `<slug>` is a short semantic name. End the plan file with the ledger lines this run produces, one per line, inside one fenced `jsonl` block. On the first turn that is not in plan mode, re-scan the ledger, renumber the block's IDs for any phase prefix whose highest sequence moved, skip any `id` already present in the ledger, append the rest to the resolved ledger path, and report the count appended. Ledger presence proves a task was planned, not completed. The ledger file itself stays read-only during plan mode; this run's ledger lines live only in the plan file's `jsonl` block until plan mode ends.

## How the review runs

Read the subject as the Read the invocation section defines. Ground only in the paths the subject names. A file subject is read in full, every line, and the report states the line count. Before launching the review phases, run a deterministic baseline check over existing linters, schemas, or git-state facts in the subject's target tree so reviews start from verified state. Then run the four review phases: CEO, design, DX, and engineering. Each phase judges the idea against clarity, impact, audience, risk, sequencing, and reversibility, recording its decisions in the register. A phase that cannot reach a decision records the open question and the remaining phases continue. If subagents are unavailable or a drafting phase has not settled after one health check, run that drafting phase inline and record `coverage: inline` in the register. In a paired run, ask only the questions the phases left open and resolve them before consolidation. Settle all four review phases before consolidating decisions into the amended plan.

From the four phases come implementation tasks. Assign internal deterministic IDs per the rules above. Append one JSON line per task to the ledger or, in plan mode, to the plan file's `jsonl` block. Update TODOs to reflect the aggregated tasks using their actual purpose and semantic description.

## Independent plan review

Once the four drafting phases converge, freeze one artifact. If writes are reserved, use a verbatim snapshot of the chat register. Otherwise use the amended plan, including the embedded `jsonl` ledger block in plan mode. Compute `artifact_sha256` from those bytes.

Run one independent assessment with `plan-review`. Start a new read-only reviewer. Never fork or resume. Give the reviewer the artifact, rubric and sources only: the frozen plan, all eight criteria and the cited source paths. Strip author rationale. Omit earlier verdicts unless the reviewer must audit one. Never self-review. Drafting does not count, and an inline verdict counts as `not run`.

Report `parent-turn: verified` or `unverified` separately from `host-instructions: excluded` or `leaked (<carrier>)`. Require verified turn separation and either excluded host instructions or disclosed, demonstrably neutral conventions. A missing field, unverified separation, bias or unknown influence invalidates the pass.

If the pass is invalid, fails, times out or returns nothing, retry once with a new read-only worker and the same neutral input. This replaces a failed reviewer, not a verdict. Never retry a disagreement or seek a second opinion. If the retry fails or no worker can run, keep partial evidence and record `not run`.

The verdict binds to `artifact_sha256`. Any later byte change, including ledger renumbering, invalidates the digest and requires a new independent review, even if no drafting phase needs repeating.

- `PASS`: record the verdict and digest with the run.
- `AMEND`: fix every supported blocking and major finding. Ask only about unresolved preferences. Record why each unsupported finding does not apply. Save the amended plan or, if writes are reserved, keep it in chat. Send the revision to a new reviewer.
- `REJECT`: stop and report the verdict.
- `not run`, missing coverage, no progress toward a supported verdict, or a repeated combination of plan digest and blocking findings: stop and report the blocker. Never count missing coverage as a pass.

Only `PASS` on the current digest permits presentation, the `Run:` line or handoff. Present the amended plan and aggregated tasks by purpose and quote the plan file path. If writes are reserved, present them in chat with all proposed paths for approval. Autoplan records no approval and never executes.

In a standalone run, stop at the final human approval gate. End the report with one line: `Run: /autopilot <plan path>`.

In a paired run, skip the usual approval stop. Only if the user explicitly requested execution and granted any required plan approval, save the reviewed plan at the quoted path and pass that path directly to autopilot.

Invoking autopilot with that path approves its local work, and its gate still fires for outward, irreversible, credential, paid, and data-at-rest acts.

## Requirements added later

When the user adds requirements to a plan already in this conversation, amend the plan file in place and append tasks with the next sequence numbers. Re-run a review phase only where a decision that phase recorded is invalidated.

## When the run stops instead

A missing subject stops everything before any write. In a standalone run, include any open questions from the register with the amended plan. A ledger write failure discards the partial append, and the result is reported as blocked with the phase reached rather than done. Until a standalone run presents the approval gate or a paired run hands the plan to autopilot, the outcome is blocked, never done.
