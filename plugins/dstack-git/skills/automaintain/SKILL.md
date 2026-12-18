---
name: automaintain
description: Maintain a repository backlog across issues, pull requests, and your own work.
disable-model-invocation: true
---

# Maintain a repository backlog

Run only when the user invokes this skill. Bind the forge, host, repository, acting account, requested operations, and revision limits before discovery. Default to `issues`, `prs`, and `mine`. Narrow to one lane with `--issues-only`, `--prs-only`, or `--mine-only`. List every page inside the requested scope. Report failed pages and treat unverified identities and revisions as read-only.

For a single PR or a repository watch, use `autowatch`. For batch comments without maintenance work, use `parallel-review`.

## Select work

- Review the backlog with the `parallel-review` procedure. Use `reviews` only for one local repair diff. Let `autowatch` run active PR repair cycles; do not start a second scheduler.
- Reproduce a defect on the pinned revision in an isolated checkout. Never execute an untrusted fork or unpinned contributor head outside a credential-free, network-denied sandbox. If local verification passes and publication is separately approved, open a fix PR from a verified feature branch. Do not publish merely because a remote exists.
- For a new issue, check each of these criteria: `path:line` citations from material opened in this run for each factual claim; a real defect rather than a preference or style opinion, reproduced or recorded with the exact reason reproduction was impossible; a verified mechanism rather than only the symptom; an all-states duplicate search by cause that succeeded with no match; a title stating the defect rather than the proposed solution; and no claim resting on material not opened in this run. On a duplicate, stop without filing and report the existing issue number or URL. If the search fails or a claim lacks support, stop without changing anything remotely. Redact secrets and private identifiers. Preview the proposed issue creation: the target repository, who will be able to see the issue, the title and the complete redacted body. File only if the user requested issue creation and explicitly approves that exact operation as previewed. If the user approves only the wording, keep the issue as a local draft. Use this rubric directly; do not invoke the user-only `propose-issue` skill on the user's behalf.

## Independent issue and repair review

Start a new read-only reviewer for each independent pass. Never fork or resume a reviewer. Give it the artifact, rubric and sources only; strip author rationale and preferred answers. Include an earlier verdict only when asked to audit it. Reviewers cannot write or authorize writes. Obtain separate approval before sending a review outside the host.

Report `parent-turn: verified` or `parent-turn: unverified` separately from `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Accept only `parent-turn: verified` with host instructions either excluded or limited to disclosed, demonstrably neutral conventions. A missing field, unverified turn separation, bias or unknown influence invalidates the pass.

If a pass is invalid, fails, times out or returns nothing, retry once with a new read-only reviewer and the same neutral input. Never retry a disagreement. If the retry fails or no worker can run, record `not run`, retain partial evidence, keep the item open and block only the dependent verdict and actions. Never self-review or count missing coverage as a pass or zero findings.

## Before each write

Refresh the full revision, account, destination and existing issue, PR or comment receipts. Check for a duplicate by cause as well as wording and by pinned revision where it applies. Give `python3 scripts/provider_pacing.py` the previous response and exact destination policy before provider requests. Serialize requests per host and wait at least one second between GitHub mutations. A wait or a helper result does not grant write authority. A rate-limit, abuse, policy or authentication stop ends writes to that host; keep unrelated work local and continue independent reads as allowed. After a timeout or uncertain result, read the exact destination and reconcile the receipt before another write. Never retry an unexplained denial or change identities to continue.

Only the parent writes. Follow host approval rules. Here, preview the exact repository, resource, action and full payload for each remote write and obtain separate explicit approval. Approval to push a feature branch does not cover filing an issue or opening a fix PR. Never push to a default or protected ref, force-push, or rewrite published history. Never auto-merge, deploy to production, publish a package or release, change credentials, spend money, or destroy data without a backup and separate authorization where applicable. Review targets without writing to them. If a hard limit blocks an action, report the action, target and rule. A local revert cannot undo a remote write.

## Report the result

Read back every approved write. Report reviewed revisions, retained findings and owners, verified local fixes, receipts, and unresolved coverage. Only the scope observed on the final revision can be reported as complete.
