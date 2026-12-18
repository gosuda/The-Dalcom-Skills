---
name: release-and-deploy
description: 'Use when shipping a merged or ready change to running users: release gating, publishing or deploying through the repository mechanism, live verification of the destination, and rollback. Not for authoring pipeline config: use ci-cd. Not for gating an open pull request queue: use gate-and-merge. Not for release notes: use developer-release-communication.'
---

# Release and deploy

Move a merged or ready change to where users consume it, verify that destination on its live surface, and roll back to a known good state when verification fails. Use only the repository's own release mechanism.

## Authority

Read-only inspection and local preflight checks run freely. Each remote or visible act needs an exact preview and explicit approval from the human in the current turn: merging onto a release base, pushing or retargeting a branch or pull request, pushing a tag, creating a release, publishing to a registry, starting or promoting a deployment stage, shifting traffic, yanking or deprecating a release, opening a revert pull request, or rolling back.

Approval covers only the exact target, commit SHA, artifact, and command previewed. It does not carry over to the next stage, to a retry after the SHA moved, or to a rollback. Silence, timeouts, and defaults never approve. Never print secret values, weaken a gate, bypass branch protection or required approvals, or force-push any remote branch. Release notes and announcements are a separate record with their own approval, they never substitute for the step 5 read-back, and this skill does not approve them.

## 1. Bind the candidate, destination, and rollback baseline

Record each of these with one value:

- Candidate: commit SHA (or ordered stack of ready changes), version or tag, artifact type.
- Mechanism: the documented release command or workflow in this repository.
- Destination: forge, registry, or deploy host; project path; environment; and the authenticated account checked via the target CLI (for example, `gh api user --jq .login` on GitHub, `glab api user` on GitLab, or the registry or deploy CLI's identity command from the repository mechanism).
- Live baseline: the version, tag, digest, or SHA users run now, and the exact command that restores it. For an immutable target, record the recovery path instead: yank, deprecate, or a superseding patch. For an initial release with no live baseline, record `none (initial release)` and the takedown, unpublish, or service-stop recovery command.

Stop if the destination, environment, or account is ambiguous or disagrees with the request.

Finish when every field above holds one value.

## 2. Pass the release gate

Run the repository's release preflight on the exact candidate SHA: build, tests, packaging and checksums, migration and environment checks. For binary releases, list the repository's supported release targets from that SHA. During preflight, verify that the packaged files include a build and matching checksum for every listed target. A failing check stops the release. Do not skip or weaken it.

Require a passing user-surface verdict (`PASS`, or `PASS with notes` with no release-blocking notes) recorded by someone other than the author after running the change the way users consume it (the real CLI, API, UI, or installed package) against the current base. A `FAIL` verdict or a missing verdict stops the release. Green CI and an approving bot review do not count.

For a stack, walk up from the lowest unmerged change. The contiguous run of changes with a passing verdict, starting at the bottom, is the most that can ship. Its highest change is the top verified unit. Anything above an unverified change waits. A change that neither contains nor depends on the unverified code may move onto the base only after an explicitly approved step 3 preview (using a new branch and pull request or an additive update, never a force-push), and needs a fresh passing verdict there before release.

Check that every verdict still covers the code it ran. If a rebase or version bump moved the SHA, compare `git patch-id` at the verified SHA with the current one. When the patches differ only in tests, docs, or lint config, the verdict stands only if the artifact builds the same at both SHAs apart from proven noise: differences that also appear between two builds of the verified SHA, or an embedded commit SHA. List each noise class with its files. Any behavioral or config change, and any target without reproducible build output, needs a fresh verdict.

Before any remote write, confirm that state and schema migrations stay compatible with the live version (rollback depends on it), that required environment variables and secrets exist in the target (presence only, checked with the target CLI such as `gh secret list` and `gh variable list` on GitHub or the deploy platform's read-only config command; if the agent lacks read access, stop and require human confirmation), and that the live health criteria plus their exact read-back commands or endpoints for each stage are written down.

Finish when preflight passes on the candidate SHA, the verdicts cover the code being shipped, and no blocker remains.

## 3. Preview and approve each remote act

Show the next act only, with:

- Target and verified account.
- Artifact: exact SHA (and the top verified unit for a stack), version or tag, checksum or digest.
- Exact command, workflow, merge, tag, publish, or stage.
- Consequence: who is affected, whether the act is reversible or immutable, and the rollback from step 1.

Wait for explicit approval of that preview. Refusal, silence, or timeout means stop with nothing mutated. Before executing, re-read the candidate SHA and release inputs. Any drift voids the approval and returns the work to step 2.

Finish when the human has approved this exact preview and the candidate still matches it.

## 4. Execute one stage at a time

Run only the approved act through the repository's mechanism.

- Stack: land the lowest unmerged change first, guarded by its verified head SHA. For a native GitHub stack or GitLab train, eligibility comes only through an explicitly user-invoked `gate-and-merge` with separate per-operation approval and read-back, for the lowest eligible open PR with all open predecessors included and membership checked even before a single PR lands; plain auto-merge is not membership, and approval never expands scope or approves a prefix implicitly. Entry is GitHub `PUT repos/OWNER/REPO/pulls/N/merge-async` with `sha`, with `gate-and-merge` selecting `merge_action=merge_queue` from verified trunk policy only when a queue is required or selected and using `merge_action=direct_merge` only for an approved direct merge permitted by trunk policy (GraphQL `isMergeQueueEnabled`/`isInMergeQueue`/`mergeQueueEntry { id position state headCommit { oid } baseCommit { oid } }`) or GitLab `GET`/`POST projects/:id/merge_trains/merge_requests/:iid` with `sha` guard to the target branch, verified by train entry and train pipeline ID and SHA, never the MR pipeline alone (checked 2026-12-18, receipts in step 5). This skill itself never enqueues, merges by queue, dequeues, or enables auto-merge. After it lands, read back that it merged into the release base, not a parent branch. Before any remote write for the next change, test the exact integration on the current base in a disposable checkout under trust rules (local serial synthetic rehearsal or `git merge-tree`, never a remote trial; synthetic is local rehearsal, not a hosted status, and never bypasses a mandatory queue or unknown policy) and check `git patch-id` and build output per step 2; on conflict, behavioral drift, or unprovable noise, stop and return to step 2 for a fresh verdict. When the verdict still holds, obtain explicit step 3 approval before retargeting the pull request or pushing an additive update (such as merging the base into the branch, never force-pushing), re-run step 2 preflight on the updated head, then obtain step 3 approval for its merge; for a native GitHub stack none of that retarget or merge-base update applies: re-read the provider-retargeted stack, keep full linear ancestry, and proceed only through the gate-and-merge eligibility above.
- Staged or canary rollout: advance one stage at a time. Each promotion needs the step 5 checks at the current stage and a new approval from step 3.

Do not edit branches, tags, bases, or deployment config while a queue, release workflow, or rollout runs. Never retry a command whose remote outcome is uncertain; read the remote state first. If something stalls, read its status and logs and report the cause before acting.

Finish when the approved act reaches a terminal state, or stops with the evidence of why not.

## 5. Verify the destination users consume

A zero exit status from a merge, publish, or deploy command proves nothing about delivery. Queues, auto-merge, asynchronous workflows, registry indexes, and rollout controllers can accept work that never reaches users.

A copied log, pasted transcript, or screenshot is not read-back; only the authoritative read, install-and-run check, or live endpoint result counts, bound to the shipped producer, version, and digest. If a public name, version page, or migration destination a release promises cannot be resolved, hold the release claim and report the missing entry instead of shipping on internal evidence alone.

Read back the authoritative state using the target's read-only CLI or HTTP client recorded in steps 1 and 2 (for example, `gh` or `glab` for a forge, the package manager or registry CLI or API for a registry, and `curl` plus the target's logs or metrics CLI for a live service). If a read-back source is unreachable, stop as `blocked` and report the missing check rather than assuming delivery.

- Forge: the merge record shows state merged, base equal to the release base, and the release tag with its assets and checksums. A queued merge (PUT outcomes: 202 pending, 409 pending job on that PR, 200 already enqueued or merged per body; GET by `details.uuid` via `.../merge-async/UUID` answers 200, creates no job, and `enqueued` is final for that job and never merged proof; GraphQL `mergeQueueEntry`), a GitLab train entry or train pipeline, armed auto-merge, or a local synthetic rehearsal is queued or rehearsed, not landed; landed requires that PR's own merged read-back plus full linear ancestry in Git, not equal refs alone. On stale or moved refs or inputs, failure, or ejection, re-read and recompute before any retry, and no landing or cleanup is assumed from queueing. Platform receipts checked 2026-12-18: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue , https://docs.github.com/en/pull-requests/reference/stacked-pull-requests , https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously , https://docs.gitlab.com/api/merge_trains/ , https://docs.gitlab.com/ci/pipelines/merge_trains/ , https://git-scm.com/docs/git-merge-tree .
- Registry: the published version resolves for consumers, and its checksum matches the built artifact.
- Live service: the running revision, tag, or digest equals the shipped build. The health path and a user-facing smoke check pass on the live endpoint. Errors, latency, and restarts stay within the stage's criteria across the observation window.

For binary releases, verify that the published assets include a build and matching checksum for every target listed in step 2.

For a package, installer or CLI, install the published artifact by its public name and version into an empty prefix outside the checkout with an isolated home, config and cache, and run one real operation; a build or matching checksum alone does not prove the consumer can run it. A checksum does not authenticate the publisher: verify any signature or attestation against the expected issuer and publisher identity. Never move or delete a public tag, even after a failed build; choose a fresh approved version. A passing read-back never widens the original approval or authorizes the next stage, retry or rollback; those keep their own exact previews and consent.

Finish when read-back matches the intended artifact and health criteria, a failed check is recorded with live evidence for step 6, or an unreachable source stops the run as `blocked`.

## 6. Roll back when live checks fail

On a wrong version, a missing or corrupt artifact, a failed smoke check, or a rise in errors, latency, or restarts, stop all promotion at once. Record the live evidence: active revision, endpoint responses, logs, and metrics.

Roll back only with explicit approval of an exact preview. Preview the rollback: the observed failure, the bad live revision, the recorded baseline, the exact command or recovery action, and any migration constraint. Wait for approval.

Use the established mechanism: redeploy or shift traffic to the prior artifact or digest, revert the change on the release base with a new revert commit or pull request, or yank or deprecate an immutable release and name the superseding fix version. Confirm by read-back that the baseline is live again or the release is quarantined.

Finish when live checks passed and no rollback was needed, when the approved rollback reads back as live or the immutable release reads back as quarantined, or when rollback is declined or blocked and live state plus manual-recovery inputs are handed back.

## Failure handling

| Failure | Action |
|---|---|
| Destination, environment, or account is ambiguous | Stop before any preview and report the conflict |
| Preflight fails, or the user-surface verdict is missing or FAIL | Hold the release and report the exact failing check, FAIL verdict, or missing verdict |
| SHA moved after verification | Compare patch-id and noise; require a fresh verdict for any behavioral drift or unprovable noise |
| Stack change sits above an unverified change | Stop below the gap |
| Preview declined, unanswered, or SHA changed after approval | Stop with nothing mutated |
| Remote command fails or its result is unclear | Read remote state; report merged, published, queued, or the exact error before any retry |
| Queue or rollout stalls | Leave branches and config untouched; report the authoritative status and the cause |
| Live check fails | Halt promotion, capture evidence, and preview a rollback |
| Rollback fails or meets an irreversible migration | Stop; hand back live state, the failing output, and the inputs needed for manual recovery |

## What to hand back

- Candidate identity (SHA, version or tag, checksum or digest) and destination.
- Preflight results, user-surface verdicts with who produced each, the stack run with its top verified unit, and any patch-id or noise files.
- Each approved act with its account and command, and the read-back showing what users receive, with the live health observations.
- The rollback baseline and, when triggered, the failing evidence, the approval, the act, and the read-back.
- Status: `shipped`, `rolled-back`, `stopped-at-verified-unit`, or `blocked`, with the exact next requirement when not shipped.
