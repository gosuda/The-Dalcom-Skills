---
name: automaintain
description: Maintain a repository backlog across issues, pull requests, and your own work.
disable-model-invocation: true
---

# Automaintain

Maintain a repository backlog on explicit invocation. Bind GitHub/GitLab scope or local export, role mapping, forge, verified host, repository, actor, operations, and revision limits upfront; fail fast on unverified identities, partial pagination, or host mismatches. Key items by `(provider, project, item_kind, id)`, defaulting to `issues`, `prs`, and `mine` (`--issues-only`, `--prs-only`, `--mine-only` narrow the lane). Reconcile every page with one disposition per item; report failed continuations as partial coverage and treat local exports as bounded to supplied items only. Read-only, summary, or selector-only invocations grant zero hosted writes.

Process independent open PRs/MRs (including drafts) in parallel with one isolated checkout per writer, dependencies parent-first, and serialized provider calls per host (`python3 scripts/provider_pacing.py`, >=1s between GitHub mutations). For single-PR watch use `autowatch`; for comment-only sweeps use `parallel-reviews`.

## 1. Stacks, selection, and offensive repair

- Explicit GitHub stacks (`stack:NUMBER`, `PR Stack N`, or explicit request for the stack containing PR P via paged `repos/OWNER/REPO/stacks?pull_request=P` with single match) restrict the run to `gh api --hostname github.com repos/OWNER/REPO/stacks/N` (checked 2026-12-18: https://docs.github.com/en/rest/pulls/stacks, https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue, https://docs.github.com/en/pull-requests/reference/stacked-pull-requests, https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously). Verify same-repo IDs and direct parent->child `base.ref == head.ref` chain from trunk `.base.ref`; stop at branching mismatches or closed middle members. Pin active full `head.sha`s, refresh parent before child, and separate inherited parent check results from child-head checks. Unlinked lists and GitLab chains are not native stacks. Never enqueue, merge, dequeue, or enable auto-merge here (`gate-and-merge` owns landing).
- Triage and review backlog items via `parallel-reviews` and `triage` states (`reviews` for single local repair diffs; never formally self-review authored PRs).
- Reproduce defects on pinned revisions (requiring a credential-free, network-denied sandbox for untrusted forks or unpinned contributor heads). Repair defects offensively at the root: parse at trust boundaries, assert invariants fail-fast, and cut over in-scope callers atomically without shims. Group requested fix PRs only when cause, target version, and acceptance condition match in one project.
- New issue proposals require opened-in-run `path:line` citations, reproduced defect + verified mechanism (not style opinion), clean all-state duplicate search by cause, defect-led title, redacted body, independent critic pass, and separate user approval of exact target, visibility, title, and body before filing.

## 2. Independent review and write gates

For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. External assessments require approval.

Before each write, refresh revision, account, destination, and duplicate receipts; halt all writes to a host on 401/unexplained 403/429/abuse/policy stops, reading back destinations after timeouts before any retry. Load `references/routine-writes.md`:
- `routine`: requested non-default unprotected feature-branch fast-forwards, requested fix PR open/update, in-thread replies, addressed thread resolutions after reply + live-head proof, and 1:1 `After a merge` follow-ups for assigned repair targets that merged mid-run.
- `approved`: new issues, formal reviews, external sends, state transitions, closures, and every ask-list item require separate approval of exact target and text. Never push to default/protected refs, force-push, rewrite published history, deploy, release, spend, or mutate credentials.

Read back every write and report local synthetic, queued/in-train, and merged states distinctly alongside reviewed revisions, isolation fields, retained findings/owners, verified fixes, receipts, and unresolved coverage.
