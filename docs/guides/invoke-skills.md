# Invoke skills

Type the skill's name before a request, in the form your harness uses. No single slash spelling covers every client, so never copy one agent's form into another.

## Invoke one skill

| Harness | Explicit invocation | Example |
|---|---|---|
| Claude Code | `/<plugin>:<slug>`; plugin skills are namespaced by plugin id | `/dstack-core:autopilot`, `/dstack-core:todos-update`, `/dstack-code:ast-grep` |
| Devin | `/<plugin>:<slug>`; plugin skills are namespaced by plugin id | `/dstack-core:autopilot`, `/dstack-core:todos-update`, `/dstack-code:ast-grep` |
| Codex | `$<slug>`, or `/skills` to pick from a list | `$autopilot`, `$todos-update`, `$ast-grep` |
| omp | `/skill:<slug>`; plugin skills load under their bare slug | `/skill:autopilot`, `/skill:todos-update`, `/skill:ast-grep` |
| Hermes Agent | `<plugin>:<slug>` entries, for example `skill_view("dstack-core:autopilot")` | `dstack-core:autopilot`, `dstack-writing:humanizer-plain` |
| Cursor | Type `/` and pick the skill by name | `/autopilot`, `/todos-update`, `/ast-grep` |

Grok and Kimi load the same authored skill tree; each harness's own documentation gives its explicit-invocation form, so use that form rather than borrowing another agent's spelling. Antigravity (`agy`) and Gemini are distinct hosts. A test of one does not prove the other, and the `agy` binary name does not make Antigravity a Gemini surface.

Names are exact: `todos-update` loads one skill, and a near miss loads nothing. Installation choices for each harness are in the [README](../../README.md#installation).

## Stack invocations

Several invocations in one message compound left to right in the order you wrote them. You can stack a workflow with a stance skill or combine compatible workflows on one line, for example `/dstack-core:autopilot /dstack-core:askme` in Claude Code (`/skill:autopilot /skill:askme` in omp), while keeping each skill's approval and authority boundaries intact. Stacking never widens either skill's authority.

## Match by trigger

A matching description makes a model-invoked skill eligible. Eligibility is not selection and grants no authority. A trigger phrase such as `Use when` may prompt selection, but the route checker only looks for such a phrase in descriptions the model can use; it cannot guarantee the model selects the skill. Name the skill yourself when you need a specific procedure.

The exception is a user-only skill whose frontmatter sets `disable-model-invocation: true`, for example `commit-push-current-branch` and `gate-and-merge`: it requires explicit invocation by name. Neither a match nor an invocation alone grants publication authority.

State the result you want. "Open a PR" includes a verified push to a feature branch on the canonical repository or an existing writable fork. "Resolve the feedback on this PR" includes the necessary repair push, replies and resolution of addressed threads. The agent checks the live revision and reads each result back without asking again. "Summarize the feedback" changes nothing. These steps run automatically, even in a batch. Say "preview only" to stop before publication. A merge or force-push requires a separate human decision on the exact revision. A project ban still applies.

If a PR or MR merges during delivery or repair, the agent checks what is still broken on the current target. It updates a matching open follow-up or opens one from the latest target with only the remaining fixes. It never reuses the merged branch. If the target already has the fix, it reports the evidence without opening anything.

With no target, hosted resolution, conflict repair and watch commands process all open PRs or MRs in the selected repository in parallel. Drafts stay drafts. Say "current branch" or give a PR, MR or comment URL to narrow the work. `width:2` limits simultaneous work, not the number inspected. Watching still requires a finite deadline. A stopped local merge takes priority over default hosted discovery.

## Pass arguments

Words after the invocation pass through to the skill, including file references. Two shapes:

```text
/dstack-core:unslop @skills/
```

```text
/dstack-core:unslop clean this draft local://skill-foundry-plan.md
```

Point the skill at the material and state the job in the same line.

A stack reference passes as words after invocation. `PR Stack 42 in OWNER/REPO` and `stack:42` in a verified repository are deliberate stack requests, and naming one PR does not expand it. Recognition grants no authority to comment, push, or merge. A named stack sets scope only (`PR Stack 42` / `stack:42`; stack 42 is not PR 42; the selector accepts `--stack https://github.com/OWNER/REPO/stack/N` or `--repo OWNER/REPO --stack N`). Scope is not eligibility (draft and trust gates still apply), not check evidence, and not queue membership; queue simulation is optional local rehearsal, and a queue or train does not prove merged. Only explicitly user-invoked `gate-and-merge` with separate per-operation human approval may enqueue, merge, dequeue, or enable auto-merge, with read-back ([merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue); [stacked PRs](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests), checked 2026-12-18).

## Choose between overlapping skills

When you cannot tell which skill fits at all, ask `dstack-guide` with your situation (`/dstack-core:dstack-guide` in Claude Code, `$dstack-guide` in Codex): it names one route, what each step does, and what must exist first, and it runs none of it.

Most descriptions end with a `Not for ...` clause that names the narrower skill. Read it and reach for the narrower one. Two cases come up often:

- A stale task list calls for `todos-update` in its resync mode. A list that needs one checkable finish per item, or a literal `TODO ADD:` line that adds one item natively and durably, also belongs to `todos-update` now; there is no separate add or enhance command. Refining a pending item never marks it complete.
- A named local defect, a `FIX:` block, or a failing verifier calls for `grill-core` as a narrow repair. The same fix invoked through `autopilot` requests the full delivery check instead. Planning the work first, with no implementation yet, belongs to `plans` or `autoplan`. See [First change](first-change.md) for that distinction on a concrete input.

## Prove a gap

When no skill fits, run `retro` in skill-gap mode. It names the owning skill or writes a missing-skill brief that proves the gap. It never invokes the match; you decide what to do with the answer.

Any claim about harness behavior beyond this page needs a check against [`distribution-surfaces`](../specs/distribution-surfaces.md), which carries tiered, dated evidence for each surface.
