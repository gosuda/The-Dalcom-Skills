---
name: autoplan
description: 'Use when the user runs /autoplan on a plan or idea. Reviews, amends, and derives purpose-named tasks. Standalone runs stop at a final human approval gate; a run paired with autoshot hands the plan over. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Autoplan

An idea or plan goes in; an amended plan and an appended task ledger come out. Standalone runs stop for human approval. Paired runs hand the plan to autoshot. Nothing here executes, publishes, or reaches the network. All effects are reversible local artifacts, discarded to recover the pre-run state.

## Read the invocation

Free-text arguments are the subject: a plan file path or inline idea.
`/skill:<name>` tokens in the arguments are routing hints; drop them before reading the subject.
`orchestrate`, `continue`, `go`, and `do it now` resume the current run and never restart it.
With no free-text subject, take the first source that yields exactly one candidate: a plan document written or approved in this session, then a plan file path named earlier in this session.
Print `subject: <what> (<how found>)` as the first output line.
When no source yields one, stop before any write with one line: `autoplan needs a plan or idea: pass a path or inline text.`

A paired run is one request that invokes autoplan together with `autoshot`, or that asks autoplan to plan and then execute. For a paired run outside plan mode, use the plan path the user named or, if none, a new `local://<slug>-plan.md`.

## Read-only until approval

If the user reserves writes until plan approval, defer every write, including the plan, ledger, and TODOs. This overrides all write instructions below, even in plan mode and paired runs. Keep the register in chat. Wait for the user's approval before writing or handing off. Leaving plan mode does not grant approval. After approval, if a file is now required, write only the exact reviewed chat bytes to the output path, then compare the written file's digest with artifact_sha256. An existing input file is not a frozen output and is not bound before that write; artifact_sha256 binds only the reviewed amended chat bytes sent for assessment. Any digest mismatch cancels the verdict for that file and requires a new freeze and a new independent review.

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

Plan mode makes the repository read-only and leaves the plan file writable. Write the amended plan to the plan file for this session: the path the user named, or a new `local://<slug>-plan.md` where `<slug>` is a short semantic name. End the plan file with the ledger lines this run produces, one per line, inside one fenced `jsonl` block. Before this plan is frozen for independent review, re-scan the resolved ledger and settle the jsonl block's IDs against it immediately before freezing. On the first turn that is not in plan mode after PASS, re-scan the resolved ledger before appending. If it advanced so a frozen id collides or renumbering would be needed, those frozen IDs are invalid: do not renumber silently, skip a line, append duplicates, or report the handoff as complete. Refreeze with IDs settled against the current ledger and obtain a new independent review; append only after that PASS. Otherwise append the block's exact frozen lines unchanged, do not renumber, reformat, or edit the plan file to do this, and report the count appended. Ledger presence proves a task was planned, not completed. The ledger file itself stays read-only during plan mode; this run's ledger lines live only in the plan file's `jsonl` block until plan mode ends.

## How the review runs

Read the subject as the Read the invocation section defines. Ground only in the paths the subject names. A file subject is read in full, every line, and the report states the line count. Before launching the review phases, run a deterministic baseline check over existing linters, schemas, or git-state facts in the subject's target tree so reviews start from verified state. Then run the four review phases: CEO, design, DX, and engineering. Each phase judges the idea against clarity, impact, audience, risk, sequencing, and reversibility, recording its decisions in the register. A phase that cannot reach a decision records the open question and the remaining phases continue. If subagents are unavailable or a drafting phase has not settled after one health check, run that drafting phase inline and record `coverage: inline` in the register. In a paired run, ask only the questions the phases left open and resolve them before consolidation. Settle all four review phases before consolidating decisions into the amended plan.

Record decisions in the decision register by class. Mechanical choices have one clear answer from the requirements and project conventions, so decide them without asking. Reversible taste choices are close acceptable options with no requirement at stake: surface them for the human at presentation without blocking consolidation. Changed-premise decisions rest on evidence that overturns a requirement, constraint, or approval the plan relied on: never decide them in the run. Even a two-file change can overturn a requirement, so file count never settles the class, and any premise change goes to the human before affected decisions proceed.

From the four phases come implementation tasks. Assign internal deterministic IDs per the rules above. Append one JSON line per task to the ledger or, in plan mode, to the plan file's `jsonl` block. Update TODOs to reflect the aggregated tasks using their actual purpose and semantic description.

## Independent plan review

Once the four drafting phases converge, freeze one artifact before any independent assessment. The frozen artifact is one exact byte sequence: the final amended plan, including the embedded `jsonl` ledger block in plan mode when that block is required. If writes are reserved, that sequence is the verbatim amended chat snapshot sent for review; an existing input file is not bound and is not a frozen copy. If writes were allowed before freezing, the plan file holds that sequence and the chat copy is identical to it. Settle ledger IDs immediately before freezing, compute artifact_sha256 from the reviewed bytes, and verify that the sent bytes match the chat copy and, only when a file was written before freezing, the file copy. In reserved-write mode compare an output file only after writing the reviewed chat bytes following approval. If copies that should match differ, stop and refreeze before review. No copy is edited after freezing except as part of a new freeze for a revised artifact.

Run one independent assessment with `plan-review`. Start a new read-only reviewer. Never fork or resume. Give the reviewer the artifact, rubric and sources only: the frozen plan, all eight criteria and the cited source paths. Strip author rationale. Omit earlier verdicts unless the reviewer must audit one. Never self-review. Drafting does not count, and an inline verdict counts as `not run`.

Report `parent-turn: verified` or `unverified` separately from `host-instructions: excluded` or `leaked (<carrier>)`. Require verified turn separation and either excluded host instructions or disclosed, demonstrably neutral conventions. A missing field, unverified separation, leaked non-neutral instructions, bias or unknown influence is invalid isolation and invalidates the pass.

Invoke plan-review once for this frozen artifact. Plan-review alone owns the sole retry for a failed assessment of these bytes, including invalid isolation: one retry with a new read-only worker and the same neutral input. Autoplan adds no second, enclosing retry for the same bytes, and never seeks another reviewer because it disagrees with a verdict. If that retry is also invalid or fails, or no worker can run, keep partial evidence and record not run. Assess a changed frozen artifact as new work. This includes an AMEND revision, a post-PASS ledger refreeze with changed bytes, or added requirements. Never reassess unchanged bytes unless a failed output comparison invalidates the verdict. In that case, refreeze the restored artifact and get a fresh independent assessment even if its digest matches. Recovery adds no retry and remains subject to the stop rules below.

The verdict binds to `artifact_sha256` of the exact frozen bytes sent for review: the chat bytes, and the file bytes only when that file was written before freezing. Any later change to those bytes, including ledger renumbering, reformatting, or adding lines to the plan file's `jsonl` block, invalidates the digest. It requires a new freeze and a new independent review, even if no drafting phase needs repeating. If the ledger advances after freezing so frozen IDs collide or would need renumbering, refreeze with IDs settled against the current ledger and obtain a new independent review; do not renumber frozen bytes silently.

- `PASS`: record the verdict and digest with the run.
- `AMEND`: fix every supported blocking and major finding. Ask only about unresolved preferences. Record why each unsupported finding does not apply. For blocking or major findings, save the amended plan or, if writes are reserved, keep it in chat as a new frozen artifact, with any ledger block settled before freezing, and send that revision to a new reviewer. Minor-only AMEND (blocking: 0, major: 0, minor: > 0) is not PASS and permits no presentation, Run line, execution, or handoff on the current digest. Fix each applicable minor, freeze the revised bytes, and send that revision to a new reviewer for a genuine PASS. If disagreement over a minor remains unresolved or the fixes produce no byte change, stop and report the blocker; never accept or defer a minor outside the frozen bytes to proceed, and never report a minor-only AMEND as PASS.
- `REJECT`: stop and report the verdict.
- `not run` (including invalid isolation after plan-review's sole retry), missing coverage, no progress toward a supported verdict, or a repeated unresolved cause: stop and report the blocker. Key unresolved causes by severity, stable location (path and section or symbol), and the essence of the evidence and required edit. Exclude the plan digest, timestamps, incidental line shifts, ledger renumbering, and other byte churn that does not address the cause. A changed digest never resets this key. If the same blocking or major cause remains after an amendment attempt, or an amendment does not address a supported cause, stop instead of sending another revision. Never count missing coverage as a pass.

Only a genuine PASS on the current digest permits presentation, the Run: line, or handoff; a minor-only AMEND never does. When a file was written before freezing, verify its digest equals artifact_sha256 before presentation or handoff. In reserved-write mode verify an output file only after the approved write; a pre-existing input file is not a frozen copy to verify against the verdict. A mismatch is a blocker, not a copy to fix by editing the reviewed bytes. Present the amended plan and aggregated tasks by purpose and quote the plan file path. If writes are reserved, present them in chat with all proposed paths for approval. Autoplan records no approval and never executes.

In a standalone run, stop at the final human approval gate. End the report with one line for the current host, never a list: `Run: <host spelling of autoshot> Implement the reviewed plan at <quoted plan path> (artifact_sha256: <exact reviewed sha256>, pass_ref: <verifiable PASS receipt or review id>)`. Include the approval evidence reference when required plan approvals already exist, and never treat printing the offer line as recording or granting approval; human invocation supplies execution intent, not proof of prior approval. The offer does nothing until a human invokes it. Approval of a review-only preview approves only the plan, never execution. Invoking it with the quoted path alone writes nothing and requests no execution. A changed digest, intervening ambiguity, or more than one subject requires a new decision. Invoking the standalone line against absent, unresolvable, or mismatched `artifact_sha256`, PASS, or approval evidence must stop and return to `autoplan` without editing.

In a paired run, skip the usual approval stop. Handoff still requires a genuine PASS on the current digest. Only when the user explicitly requested execution, granted any required plan approval, and the verdict is a genuine PASS on the current `artifact_sha256`, hand off an explicit implementation request to autoshot carrying the quoted plan path (for example `Implement the reviewed plan at <quoted plan path>`), the verified `artifact_sha256`, and the user's explicit execution intent and plan approval evidence. When writes were allowed, that file already holds the exact reviewed bytes. Do not rewrite it. Verify its digest equals `artifact_sha256` before handoff. When writes were reserved until approval, write the exact reviewed chat bytes to the output path unchanged and compare the written file's digest with artifact_sha256 before handoff; do not bind a pre-existing input file before that write. If approval is missing, stop. Missing approval is not a `PASS` and permits no handoff.

Invoking autoshot with that quoted path alone writes nothing and requests no execution; only an explicit implement request enters delivery. Its gate still fires for outward, irreversible, credential, paid, and data-at-rest acts.

## Requirements added later

Added requirements are a changed artifact, including after PASS. In reserved-write mode revise the chat snapshot only; otherwise revise the plan file as new unreviewed bytes. Any byte change, added requirement, or ledger-ID change invalidates the prior verdict. Settle ledger IDs against the current ledger, freeze the new bytes including any new ledger block lines, and obtain a new independent review before presentation, the Run: line, or handoff. Re-run a drafting phase only where a decision it recorded is invalidated; the old PASS never carries to the revised bytes.

## When the run stops instead

A missing subject stops everything before any write. In a standalone run, include any open questions from the register with the amended plan. A ledger write failure discards the partial append, and the result is reported as blocked with the phase reached rather than done. Until a standalone run presents the approval gate or a paired run hands the plan to autoshot, the outcome is blocked, never done.
