# Autopilot: pipeline gates and the autofix-then-halt state machine

This file is the authoritative source for every phase gate, its autofix arm, and halt behavior. `SKILL.md` summarizes the process; this file defines the exact criteria, invariants, and state machine. It is self-contained: on any conflict within autopilot, this file governs both mechanics and doctrine directly. No external baseline or peer doctrine is needed to interpret or enforce these gates.

## Phase state machine

`P` is the current phase. `A(P)` is the repair operation, if the phase has one.

```
RUN(P):     Run the phase, then CHECK(P).
CHECK(P):   On pass, ADVANCE. On failure, DECIDE(P).
DECIDE(P):  If a new repair is supported and authorized, REPAIR(P).
            Otherwise, HALT(P).
REPAIR(P):  Integrate the repair. If the candidate changed, CHECK(P).
            Otherwise, HALT(P).
ADVANCE:    Run the next phase in order: execute, simplify, review, finalize, report.
HALT(P):    Stop dispatch. Hold new writes, collect active workers, and report.
```

Invariants the machine enforces:

- Convergence: Key failed states by target and base, candidate tree OID or patch ID, and normalized unresolved causes. Exclude timestamps, head IDs and incidental line shifts from the key, not from receipts. Halt as `non-converged` when a failed state recurs, including A to B to A. Keep stalled findings open with an owner. An unchanged read can confirm stability, but is not another review or repair.
- No red advance: `ADVANCE` is reachable only from a passing `CHECK`. A red gate never enters the next phase.
- Report is terminal and unconditional: Both the success tail (after finalize passes) and every `HALT(P)` route to `report`.
- Publication authority: A configured remote, approval to work locally, or approval of the target alone is not authority for a remote operation. Only the parent may send a separately requested remote operation after explicit approval of its exact current action, target and payload. Never push to a default or protected ref, force-push, or rewrite published history. A local revert cannot undo remote writes. On halt, preserve observed remote receipts and require new approval of the exact current action, target and payload for an outward correction. Local work is reversible with version control as local rollback; without explicit per-operation approval, the chain remains local-only. In `mode:stack`, finalize stops at verified handoff with zero PR merges and zero post-handoff pushes without fresh explicit approval of the exact current action, target and payload, and every resumed turn or audit tick preserves that lock.
- Gate integrity: loosening any gate (raising a budget, adding an allowlist entry) requires independent verifier proof and explicit human approval. Disabled or soft-failed checks are removed, never accepted, and forge-enforced approvals are never bypassed.
- Local-only execution: When `git remote` is empty or `mode:local` is active, no remote is invented or contacted; finalize runs local checks and creates atomic commits locally only under commit authority. A configured remote by itself grants no remote operation authority.
- Commit authority: a commit in any phase needs authorization from the approved plan or the invocation. This covers the simplify cuts and their reverts as well as finalize. Without it, every phase passes the restriction to the skill it dispatches: `simplify` and its routees apply each cut as an uncommitted increment, a red increment is reverted in the working tree, and the run ends with the verified tree uncommitted. In `mode:stack` or stacked-branch plans, stacked branches require local commit authority; without it, halt before execute and ask for local commit authority.
- Receipts: a gate passes only on a receipt another reader can check. Execute: each verifier command with its exit code and the names of the new or changed tests its output shows. Simplify: the `simplify result` block, quoted. Review: the reviewer's verdict with its critical and high counts. Finalize: the finalizer report with its check results and the commits or the pull request URL. An autofix arm: the `grill-core` root cause line. A gate without its receipt has failed: report it as HALT with the reason `no receipt`, never as passed. A phase reports `skipped` only when an earlier HALT kept it from starting.
- Inherited failures: a failure is inherited only when the preflight baseline holds the same identity and the diff does not touch the file it names. Every other failure is red. Inherited failures never block, and the report lists them on its `inherited:` line. Review applies the same rule: a critical or high finding in code the diff does not touch is inherited and does not block. In a stack, a pre-existing failure already recorded in the default branch or parent-layer baseline does not block a child layer unless the child copies it or newly reaches it.

## Precondition: before execute

The chain begins only when an approved plan exists, in one of three forms.

- A plan the user approved through the harness plan mode (`ExitPlanMode` in Claude Code), or a plan file the user approved in writing.
- A plan subject in the invocation: a plan file path, a `local://` plan, or a plan written or approved in this session. Invoking autopilot with it approves local, reversible work on that plan under the limits SKILL.md states and grants no remote operation authority. An idea with no plan is not a plan subject.
- An itemized request in the invocation message itself, where every item names a location (file, symbol, test, or a review finding with its file and line) and the expected change or the check that proves it. A review findings list qualifies when each finding carries a location and a fix. A list introduced as examples ("for example", "such as", "e.g.") covers only the items it lists; ask before extending it to unlisted siblings.

Anything else fails the precondition: open scope such as "fix the rest", items without a location, or a goal with no expected change. autopilot never writes an unrequested plan silently, and "scope unknown" has no autofix arm. Unless invoked in `mode:idea` with an explicit idea to review and execute, HALT before execute and require an approved plan or `mode:idea` invocation (which grounds repository facts with at most four read-only scouts, reviews across CEO, Design, Developer experience, and Engineering perspectives, presents the amended plan, decision register, and scope boundaries at the approval gate, and only then enters these same gates). The report names the plan source on its `plan:` line. Steering words sent after an invocation (`orchestrate`, `continue`, `go`, `do it now`, `workflowz`, `Don't ask`) resume or widen work and approve nothing, and an invocation with no subject is not approval.

## Preflight: before execute

Before the first edit, record three facts that the gates and the report use.

1. Verifier commands: resolve the repo-native build, type-check, and test commands from repository files (task runner, manifest, CI workflow) and name each one.
2. Host tools: every program those commands invoke is present, and its version matches any pin the repository declares (for example `rust-toolchain.toml`, `.nvmrc`, `.tool-versions`, the `toolchain` line in `go.mod`, `engines` in `package.json`). When the repository ships a doctor or setup-check command, run it. A missing tool or a pin mismatch halts before execute with the tool, the expected version, and the observed version. Record free memory and disk space as observations, never as a gate.
3. Baseline failures: run those commands once on the pre-change tree and record every failure by identity: test name, or diagnostic rule plus path plus message. An empty set is a clean baseline. This set is the only evidence that may later call a failure inherited.

Host facts learned later in the run, such as a missing interpreter, a shell quirk, or a path form the platform rejects, are recorded the moment they cause a failure. The report carries them on its `host:` line, and its `next:` line names `compound` when one should outlive the run.

## Per-phase gate definitions

The semantic phases are **execute**, **simplify**, **review**, **finalize**, and **report**. Gate names correspond directly to each gated phase: **execute**, **simplify**, **review**, and **finalize**. `grill-core` is an autofix arm attached to `execute` (for verifier failure) and `review` (for critical and high findings), not an independent phase. `report` is terminal and gateless, running unconditionally on success or halt.

| Gate | Phase / operation | Pass criteria (exact) | Autofix arm A(P) | At halt |
|------|---------------|-----------------------|------------------|-----------------------|
| execute | execute (orchestrated) | Orchestrated execution covers implementation and local verification only, returning a structured summary; the plan's steps are implemented, the repo's formatter check and linter pass on the changed files, and the repo-native verifier (build / type-check / test, as the repo defines) exits clean apart from inherited failures, and proof of reach holds: the verifier output names each new or changed test (a selection that matched zero tests proves nothing), each new test was observed failing with its fix absent, and a user-visible fix ran once through its real entry point (the binary, CLI, endpoint, or screen a user touches). In `mode:stack`, each ordered layer boundary is verified bottom-up, replaced paths are removed with no fallback to the old path, and the complete top-to-bottom path plus every acceptance-changing layer boundary runs on the real surface. It must not run the simplify, review, finalize, or CI phases; autopilot owns those. | Use grill-core on verifier failures unless the parent can fix the known cause directly. Integrate and check the repair only when DECIDE permits it. | HALT → hand off the verifier failure and the diff so far |
| simplify | simplify | `simplify` ran and its quoted `simplify result` block shows code `0`, `11` (empty diff), or `12` (false-positive-only); behavior preserved. The code is read only from that block. | none distinct, `simplify` self-reverts a behavior regression (its exit `13`) internally | HALT on exit `14` (new bloat) or `15` (mixed-concern commit): these need a human re-plan |
| review | review (`reviews` by an independent reviewer) | An independent reviewer ran `reviews` on the in-scope diff against the approved plan and its acceptance criteria and returned a verdict with file-and-line findings. After every integrated repair, a new reviewer checks the changed candidate and the native verifier runs again. No critical or high finding may remain. Block on demonstrable critical or high head defects (including user-facing bugs, failed gates, unhandled error paths, scope creep, stubs, or wrong shipped doc); in a stack, parent-layer pre-existing defects do not block unless copied or newly reached, and an upper layer updated by merging its moved parent retains its independent review verdict when the `git patch-id` of its net diff against its parent is unchanged. | Use grill-core for supported critical or high findings only when DECIDE permits it. | HALT → hand off residual critical/high findings |
| finalize | finalize (local checks, atomic commits, separately approved push/PR) | Finalizer report returned: checks green; in full mode, a separately requested remote push or PR created/updated only after explicit approval of its exact current action, target and payload, with no push to a default or protected ref, force-push or published history rewrite; in local-only mode, commits made when authorized (else the tree is left uncommitted) and push skipped. The report carries review findings, check results, publication classification, and PR URL or local-only status. In `mode:stack`, the stack root targets the default branch and each dependent PR targets its parent branch, lower-head moves merge into upper branches bottom-up without rebasing pushed history or force-pushing, fresh required checks are green on every current head, updated commits and targets are re-previewed for explicit approval of the exact current action, target and payload before pushing (halting on foreign pushes or non-fast-forward updates), and the run stops at verified handoff with zero PR merges and zero post-handoff pushes without fresh explicit approval of the exact current action, target and payload. | none; a finalizer refusal (push refused, checks blocked) is a deliberate safety stop, not a defect to patch | HALT → hand off the finalizer's blocked report and the unpushed commits |

`grill-core` is an autofix arm (supporting `execute` and `review`), not an independent phase, and has no separate gate. `report` is the terminal reporting phase; it evaluates no gate and always runs.

Declare dependencies, give each worker an exclusive scope and working rules, and tie each phase's evidence to HEAD and the diff SHA-256. Check the integrated candidate again. Assign repairs to a new reviewer for assessment. Never advance past a failed gate. Keep scheduling in `schedule-dependency-waves` and composition in `diamond-task`.

Start a new read-only reviewer for each independent pass. Give it the artifact, rubric and sources only; strip author rationale and earlier verdicts unless the assignment audits that verdict. Never fork or resume a reviewer. Verify turn separation and report `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Accept only verified turn separation and excluded or demonstrably neutral inherited conventions; treat missing fields, unverified turn separation, bias or unknown influence as a failed pass. Retry once with a new worker and the same neutral input; if the retry fails or no worker is available, record `not run`, retain partial evidence and halt the review gate. Never substitute self-review or report zero findings.

## Build inside the boundary

During execute, implement under these orchestration rules using the plan's assigned executor, or parallel orchestration when none is named:

- Run the native test suite first on the pre-change tree to establish the clean baseline before mutating code.
- Partition tasks into disjoint write sets so each worker owns its target paths exclusively. Shared files (manifests, shared configuration, top-level index) are edited only by the parent orchestrator after workers stop. Serialize tasks that touch the same file; never run concurrent writers on shared paths.
- Workers implement against independent behavioral invariants: write the failing behavioral assertion before the code change, observe it reject the missing behavior, then implement the change. Each test must detect a plausible real fault and survive internal refactors (no fixture or snapshot oracles). Plain prose and mechanical registration changes need no new tests.
- Workers skip repository-wide suites, linters, formatters, and verification gates unless explicitly assigned a dedicated test role; a worker needing seam proof runs only the narrow test covering that seam. The parent orchestrator owns all combined verification and gates after writers stop.
- Reject scope widening: when unexpected complexity crosses the approved boundary, stop and flag it rather than editing outside the approved list.
- In `mode:stack`, map ordered layers and boundary contracts before editing, keep independent units off the default branch in parallel, stack a branch only when it builds on an earlier layer, assign one owner per layer or pull request, and build bottom-up verifying each boundary and removing replaced paths before advancing.
- Judge delegated workers by observable side effects (commits, ledger updates, verifier output), not status text alone; answer workers waiting on decisions and replace stalled workers rather than waiting indefinitely.

## Prove it on the final tree

After writers stop, the parent takes exclusive control of verification. Every repair, review-autofix, or simplification mutation to source, test, or configuration files invalidates the relevant prior proof. The gate that owned the mutation, and every earlier gate whose evidence the mutation could disturb (at minimum the execute native suite), must rerun on the final post-mutation tree before `DONE`. Evidence collected on a pre-mutation tree never closes a mutated tree.

One narrow exception applies in `mode:stack`: a verdict covers a patch while green checks cover a head. When merging an updated parent branch into a dependent layer (without rebasing pushed history) leaves the `git patch-id` of that layer's net diff against its parent unchanged, its prior independent review verdict stands, while the new head still requires its own fresh checks pass and a re-preview for explicit approval of the exact current action, target and payload before pushing. Any merge conflict edit or code change that changes `git patch-id` invalidates the prior review verdict and triggers re-verification sized to the delta (independent re-review of the changed files plus targeted verifier for conflict resolution or minor fix, full independent review for new behavior or redesign, and head checks only for wording-only edits):

- Execute: run the repository's native verifier, confirm every acceptance criterion, and verify each new or modified behavioral test fails on the missing behavior and passes with it. In `mode:stack`, exercise the complete top-to-bottom path and every acceptance-changing layer boundary on the real surface with no fallback to replaced paths.
- Simplify: simplify within approved scope while preserving behavior and invariants, then rerun the native suite on the simplified tree (or revert on regression and rerun).
- Review: run an independent `reviews` pass; after each repair permitted under DECIDE, require a new review and fresh checks, rerunning both the native suite and a re-review of changed files on the final post-repair tree.

## Local-only detection

Run `git remote`. Empty output → local-only; also forced by `mode:local`. A configured remote is not authority for any remote operation; only a separately requested remote operation with explicit approval of its exact current action, target and payload permits one.

Local-only effect:
- finalize: the finalizer runs the local check suite, makes atomic commits only when authorized, and skips push and PR creation. No remote is invented. The report states `mode: local-only` with the unpushed commit list, or `uncommitted` when no commits were authorized.
- report: report still runs and the report states `mode: local-only` with the unpushed commit list, or `uncommitted` when no commits were authorized.

## Halt handoff format

On `HALT(P)`, the report phase emits a handoff so the next operator resumes without re-deriving state:

```
HALT at <phase> (gate <gate-name>)
reason:        <one line: what the gate measured and why it stayed red>
autofix tried: <A(P) name + outcome | none, not autofixable>
residual:      <the findings / verifier output / refusal that remain>
state:         <commits made (sha + subject), pushed? PR url?, working-tree dirty?>
next:          <the single action that unblocks: e.g. "return to plan mode for a narrower approved plan", "resolve test X", "authorize push to <branch>">
```

## Report format (success or halt)

```
autopilot report
mode:          <full | local-only | stack | stack+local-only> [+ headless]
task:          <one line>
plan:          <plan mode | plan file <path> | invocation items <count>, each checked against the invocation message>
host:          <verifier commands named | tools checked, with expected and observed versions | facts learned in this run, or none>
phases:        execute <✓ | HALT> · simplify <✓ | HALT | skipped> · review <✓ | HALT | skipped> · finalize <✓ | local-only | HALT | skipped> · report ✓
autofix:       <grill-core firings in phase order, one per phase that fired: execute: <root cause line>; review: <root cause line> | not needed, every gate passed on its first check>
gates:         <per gate, pass or fail with its receipt: execute verifier commands, exit codes, and new test names; the quoted simplify result block; the reviewer verdict with critical and high counts; finalize checks plus commits or the pull request URL>
inherited:     <baseline failures and out-of-diff findings left as found | none>
commits:       <sha + subject per commit>
remote:        <pushed branch / PR url | local-only, not pushed>
stack:         <in mode:stack, root-to-tip per layer/PR: branch, base, head SHA, net-diff patch-id status if parent merged, independent verdict, checks status, boundary proof | n/a>
next:          <one exact action for the human, such as "authorize the push of 17 commits to origin/<branch>" | none>
outcome:       <shipped | verified-handoff (no merge) | HALT at <phase> (gate <gate-name>), see handoff above>
```
