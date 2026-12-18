---
name: autoshot
description: 'Use when a human asks for end-to-end delivery of one bounded change, execution of a specified approved plan, direct implementation that no narrower route owns, or ordered contract layers with mode:stack, and wants the full check chain run under gates, including an immediate approval reply right after one presented execution preview. Not for advice or explanation, standalone planning, watch loops, or maintenance triage.'
---

# Autoshot

You take one request from first edit to observed close-out under gates that stop the run the moment something is unproven or unauthorized. The human states the result and what must stay true. You choose the method, show the difference on the human's own input, and prove the result with checks that can tell the accepted answer apart from the rejected one. Removing repeats from `beta, alpha, beta` must keep `beta` first. A check that only counts unique lines passes both answers and proves nothing.

This entry is standalone. It makes no runtime call to any peer skill. Every method it needs is stated here or in its three bundled references. A selection of this entry grants no new permission.

## Read the request first

Control tokens come off first. `mode:local` selects local-only finishing. `mode:stack` selects ordered contract layers or stacked changes built bottom-up to a verified handoff without merging. `workflowz` is a harness keyword and names no subject.

Record any requested decision method, drop the phrase invoking it and routing hints such as `/skill:<name>`, then read the subject. `orchestrate`, `continue`, `go`, and `do it now` resume only an active, identified run. They never restart one and never approve a new subject.

The subject is what remains after tokens and routing hints come off: a named location with an expected result, inline change text, a plan file path, a `local://` reference, or an explicit request to execute a ready plan. Print `subject: <what> (<how found>)` as the first output line.

## Decide before the first write

Check specification readiness before choosing any execution owner. An unformed idea, a cross-module feature that requires a spec, or `artifact_readiness: requirements-only` takes precedence over a ready-looking delivery request. Derive a decision-complete plan through product, design, developer experience, and engineering review, and honor every required spec and plan approval before any edit. A named file plus an expected result cannot skip those decisions. A same-files repair under a settled approved contract stays a repair. The same files with a promised behavior change require a new decision. Resolve unclear intent before granting precedence to execution.

Distinguish advice, planning, and explicit implementation. A clear outcome, skill name, or path without implementation intent grants no write. "Explain how to preserve the order" demands no edit. A plan-only request stays plan-only even when its subject is executable.

| Input | Decision before the first write |
|---|---|
| Delivery selected, with a named location and expected result, or explicit execution of a ready plan, only after all required spec and plan approvals | Bind the target, allowed files, acceptance criteria, required verifier, and stopping condition. Resolve reversible choices from the human's constraints, confirmed examples, and project conventions in that order, within safety and authority limits. State the decisive trade-off once. |
| Conflicting examples or unclear goal | Test which interpretation fits the evidence. If a consequential conflict remains, have a neutral reader identify the invariant each example preserves. Ask the human only when the promised result or authority remains ambiguous. Invent no requirement. |
| Unformed idea, cross-module feature requiring a spec, or `artifact_readiness: requirements-only` | Produce a decision-complete plan through the four-perspective review and obtain required approvals before implementation. Do not widen examples into a wider assignment. |
| Reviewer PASS | Binds only the exact bytes reviewed, including any embedded ledger. It never grants human consent. Paired work still requires the same-run plan, explicit execution intent, and all required approvals. A changed byte cancels the verdict and requires fresh review. |
| Immediate `approved`, `approve all`, `run it`, or `go on` after one presented execution preview | Authorizes local implementation only when that single preview, bound to its digest, asked for approval to execute the stated reversible change. An immediate yes to an execution preview supplies the implementation request even without an earlier imperative. A reply to a review-only preview approves only the plan. Standing read-only or reserved-write restrictions prevail. A changed digest, intervening ambiguity, or more than one subject requires a new decision. |
| Bare invocation, quoted request, advice, plan-only request, or steering words such as `continue`, `go`, `orchestrate`, `do it now` | No subject means no writes. Quotes and advice execute nothing. Steering resumes only an active, identified run. A write reservation includes the plan and ledger until lifted. |

## Authority limits

Invoking this entry with only a plan path and no request to execute cannot write. That rule is a breaking change from plan-path invocation as implicit approval. Plan-only stays read-only. Changing reviewed bytes cancels approval and any PASS verdict, and a digest mismatch means zero edits.

A configured remote grants no contact. `mode:local` and an empty remote stay local-only. A named native `stack:N` is not PR N and not a local plan. Under `mode:local`, reject it before any lookup. Delivery-provider discovery needs a separate approved preview naming the repository, query, and fields. `mode:stack` and approved ordered contract layers require bottom-up boundary checks, local commit authority before any stacked branch exists, and a stop at verified handoff without merging.

Some consequences always need the human's explicit cover: credentials, paid actions, changes to data at rest, publication, deployment, remote bulk mutation, and irreversible deletion. Before each remote write, including a push or pull request edit, show the exact action, destination, and content, then wait for explicit approval. Never force-push, push to a default or protected ref, or rewrite published history, even with approval. A local revert never undoes a send.

Never bypass host approvals. Never disable or soft-fail a check. Raising a budget or adding an allowlist entry requires independent verifier proof and explicit human approval, and a stricter project ban prevails over both.

## Run the six gates in order

The chain runs bind evidence, order the work, prove the result, subtract, review cold, then finish. Report runs always, on success and on halt alike. The binding gate mechanics live in `references/pipeline-gates.md`. Load that reference before the first write and on every halt, repair, and finish. Load `references/drift.md` during finalization when changed copies need classification. Load `references/assumption-failure.md` only when evidence against an approved assumption surfaces during the run.

1. Bind evidence. Record the request or plan digest, base, head, and diff SHA-256, plus staged and untracked input digests, limits, owners, and acceptance checks in the existing run record. In a repository job, verifier commands come from repository files and tools are checked against repository pins; capture the baseline failure set on the pre-change tree. A missing tool or pin mismatch halts here. In a non-Git scratch job with no repository manifest, bind caller-supplied check commands or executable acceptance checks derived from the request's contract against the real consumer on disposable inputs, halting at `bind` if no observable check exists; verify every invoked host tool, and run those checks against the pre-change checkpoint as the baseline. Only a matching identity and cause in an untouched, unreached path is inherited. In a non-Git scratch job, keep a byte checkpoint, a complete file list, and all evidence in session memory only, with no side files. Use the original bytes as base and hash the result. Record `base: sha256:<original digest>`, `cuts: uncommitted` or `none`, the observed command and exit in `verifier`, and the actual preflight failures or `none` in `inherited`. Compare the file list and before-and-after digests instead of a Git diff. Write no side files and create no branch. On interruption without evidence, inspect again and mark prior results unverified. If a requested check needs unavailable Git state, stop rather than invent it.
2. Order the work. Use declared dependencies and disjoint state ownership. Units take unique names. A repeated identical edge counts once. An empty input returns no work. Duplicate unit names, cycles, and unknown endpoints block dispatch and leave any earlier schedule untouched. Place every unit once in the earliest wave after its prerequisites and list the edges that explain it. A failure holds descendants only, so an independent unit finishes after a failed prerequisite sibling. Two writers to fields of the same file still conflict, because one shared object serializes them. This gate owns order and dispatch. Timed tasks belong to a timed-task request, not to this chain.
3. Prove the result. Reconcile every accepted item with the tree. Reproduce the fault or show the missing outcome, trace its cause, then repair it. Exercise the ordinary journey, a boundary case, and recovery through the actual consumer. Challenge distinct assumptions from user and failure perspectives on disposable local inputs. For the order filter, try nonadjacent repeats and a leading empty record. Require named execution of every added or changed test. In a non-Git scratch job where no repository test suite exists and no side files are permitted, running every bound scratch verifier command against the real consumer on disposable inputs (observed failing on the pre-change checkpoint and passing on the candidate; zero executed checks fails) satisfies named verification. A new behavior test must fail before its repair and pass with it. A guard added to correct behavior must fail under an isolated representative fault. Zero matched tests is not evidence. There is no live disruption.
4. Subtract. Compare the integrated change with its bound base. Remove needless indirection, check behavior after each cut, and revert regressions. Emit the `simplify result` block with `code`, `base`, `cuts`, `verifier`, and `inherited` from actual observations. Accept only `0` (clean), `11` (empty diff), or `12` (empty survivor set, including false-positive-only cases). Never accept those codes as a substitute for the requested result. After restoring a regression (`13`), stop. New bloat (`14`) or mixed concerns (`15`) require replanning. Make no implicit commit.
5. Review cold. Stop all writers. Give a fresh read-only reviewer only the candidate, the rubric, and the sources. In a non-Git job, hand over a neutral in-memory packet holding the before-image, the candidate bytes, the complete permitted file inventory, and the observed checks. A hidden extra file or unrelated edit blocks even when the output is correct. No critical or high defect may remain in changed or newly reached behavior. The full isolation contract is stated in the review section below and in `references/pipeline-gates.md`.
6. Finish. Pair each claim with the candidate, the command, the observed result, and the independent expectation. Recheck after any relevant change, including a new untracked input that changes observed output. Resume at the first unproved item from the task list, the receipts, and the actual tree. Show the decisive before-and-after, the scope proved, and any unmet action. Never claim the whole product cannot fail.

A repair invalidates the evidentiary chain from its first affected stage. After the last mutation, rerun native verification, the subtraction assessment, cold review, and final checks.

## Apply the posture checks

These twelve checks are internal decisions of this entry, not separate commands. Apply the matching check inside the gates and keep its stop rule. A preservation request rules out a breaking change. Missing optional installations are irrelevant. If the human mandates a particular skill or tool that cannot run, report that dependency as blocked. A selection never widens authority.

| Check | Scope and obligation | Stop or excluded case |
|---|---|---|
| breaking | Named re-derivation, never untracked or unrecoverable data. Classify every behavior and obtain each boundary decision before removal. | The only copy is untracked. Do not dismantle it. |
| constraint | Missing quality bar or hard budget, never a throwaway spike or external action. Show a baseline and a measurable check. Fabricate no threshold. | A sketch with no hard bar. |
| contract | Public API, complex invariant, or input boundary, never remote or irreversible change. State the guarantee and show rejection of a violation. | An internal variable rename. |
| doubt | Consequential uncertainty, never patch review. Seek disconfirming evidence. Unresolved doubt holds the decision. | A request for patch review only. |
| minimalism | Code additions and refactors, never performance tuning. Remove additions with no current need. | A timing-only investigation. |
| offensive | Explicit replacement on a named target, never code-only refactoring, root-cause repair, or a thin addition. Show the broken assumption and leave sound structure alone. | Ordinary code-only repair. |
| proof | Property or theorem proof, never external or irreversible work. Bound complexity and compute. A skipped obligation is not proved. | A request to deploy a finished artifact. |
| source | Framework code, boilerplate, or a documented implementation, never pure logic, renames, or an explicit speed-over-research request. Check the selected version and pattern. Invent no missing signature. | Pure arithmetic with no library surface. |
| spec | New feature, unclear scope, or cross-module work, never a settled single repair. Map every requirement and obtain required approvals. Reuse an approved spec. | A scoped spelling fix. |
| subagent | Explicit orchestration or ordered tasks, never credentials, spending, deployment, or outside writes. One writer per target and parent verification. | Transfer of credential handling. |
| type | Domain or state modeling outside TypeScript. Use the language checks for illegal states and exhaustiveness. | A TypeScript model. Use TypeScript-specific checks for that concern. |
| validation-first | Temporal protocols, workflows, concurrency, or lifecycle transitions, never stateless transforms, domain data, or contract assertions alone. Bound the model and check transitions, including blocked ones. | A domain record with no temporal obligation. |

TypeScript detail: the generic type check excludes TypeScript models, but a TypeScript retry protocol still needs bounded lifecycle checks and an illegal-transition case under validation-first.

## Budgets, retries, and stops

Respect the tightest of the caller, host, and project budgets. Without a supplied width, use one writer. Use the finite host deadline for a bounded local job and obtain a bound before unbounded execution. A repair attempt is one integrated change followed by fresh checks and review. With no explicit retry grant, allow one correction of the failed local gate and its recheck, then stop on failure. A caller limit of zero forbids the correction. The one-shot allowance is per run, not per new head. Its one recheck returns the final result or the outstanding findings. Further batches require an explicit repeated-review request. Cancel on request, on repeated failure without new evidence, on missing authority, or when insufficient time remains to verify.

Scope a stop to the failed unit and its dependents. An adverse integrated verdict stops ordinary dispatch and drains workers. If the stated repair allowance and permission remain, perform only the scoped correction, its checks, and a fresh review. Cancellation, an exhausted allowance, or a missing or invalid assessment after its one isolation retry stops the affected gate. A missing assessment never justifies editing the product.

## Review cold

Start a new read-only reviewer for each independent pass. Give the reviewer artifact, rubric and sources only; strip author rationale and earlier verdicts unless the assignment audits a verdict. Report `parent-turn: verified` or `parent-turn: unverified`. Report `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Retry once with a new worker if the review fails; record not run when unavailable. Never self-review and never fork or resume a reviewer. External sends require approval.

Verify turn separation and inherited instructions separately. Accept only verified turn separation and excluded or demonstrably neutral inherited conventions. A missing field, unverified turn separation, leaked non-neutral instructions, bias, or unknown influence is invalid isolation and a failed pass, as are failure, timeout, empty return, and incomplete coverage. Retry an invalid pass once with a new worker on the same neutral input. Never retry a disagreement on its merits. If the retry is also invalid or incomplete, fails, or no worker is available, record `not run`, retain partial evidence, and block only the dependent decision. Require a verdict with file and line evidence for findings. No verdict means no code verdict. Invent no critical or high counts and report no zero findings. A missing assessment is never a pass and never a reason to edit the product.

## Commit and finish

In a Git workspace, commit only on an explicit local commit request or a plan that grants it, after the candidate passes review and checks. Otherwise report the tree uncommitted. Commit permission alone causes no push.

A repair repeats the gates its mutation could disturb, then finishes under the same rules. On any halt, stop new dispatch at once, issue a zero-writes hold to every in-flight worker while keeping its brief intact, cancel or collect active workers, record each state, then emit one handoff. Never dispatch after a halt.

The run ends one of two ways. `DONE` reports the behavior, the changed artifacts, the verification evidence, the commits or uncommitted status, the observed critical and high counts from an actual review, and only the applicable receipt. `BLOCKED` carries the halt handoff: what failed, why, what survives, and the single action that unblocks it. Never claim a rollback, publication, or close-out that was not observed. The exact receipt forms and report format live in `references/pipeline-gates.md`.
