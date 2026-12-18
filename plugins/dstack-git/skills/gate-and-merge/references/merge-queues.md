# Merge queues, trains, stack landing, and synthetic preview

Load this when native policy is `required`, `enabled`, or `unknown` for the exact target branch; when a GitHub PR Stack member or a GitLab merge train entry lands; when a synthetic rehearsal is a candidate path; or when building input for `scripts/merge-queue.py`. Essential permission and proof rules stay in SKILL.md. Every operation here still needs its own separate per-operation approval and read-back.

## Policy first, one target at a time

Bind one verified forge host, including an explicit port when the host uses one (self-managed GitLab especially: keep the port in `--hostname`/`--host`, remotes, and URLs; do not strip it), one target repository or project, and the actual final target branch: an ordinary PR's base branch, a GitLab MR's `target_branch` read back at entry, or, for a native GitHub stack member, the trunk (the lowest member's `.base.ref`). A stack member's temporary direct base branch never determines final target policy. Work that targets different final branches is separate pinned runs, never one list.

- `required`: the forge requires its native queue or train for merges to that branch.
- `enabled`: a native queue or train is available for that branch but was not read back as required.
- `unavailable`: verified absent for that host, repository or project, and branch.
- `unknown`: evidence is missing, conflicting, or the host is self-managed and unverified. Hold. Never discover policy by trial: do not enqueue, add to a train, or merge to see what happens.

Plain auto-merge is not membership in any path below.

## GitHub native merge queue (ordinary PRs and stack members)

Enter only with separate exact approval on the pinned target and full head SHA, SHA pin, and no bypass flag. Choose `merge_action` from the read-back policy for the actual final branch (for a stack member, its trunk): add `merge_action=merge_queue` when that branch requires a queue or native queue is the selected path, and set `merge_action=direct_merge` only when policy permits the approved direct merge. An omitted action defaults to `default`, which can enqueue on a branch with a configured queue. Unknown policy holds; never default to bypass and never trial-enqueue to discover policy. For a stack member, enter only for the lowest eligible open member after checking every open predecessor (see GitHub PR Stack landing below), and name the targeted member, pinned head SHA, every open predecessor, and the trunk policy basis in the approval preview. In the block below, the first PUT line is the queue form and the second PUT line is the direct async form.

```
gh api --hostname <host> -X PUT repos/OWNER/REPO/pulls/N/merge-async -f sha=<FULL_HEAD_SHA> -f merge_action=merge_queue
gh api --hostname <host> -X PUT repos/OWNER/REPO/pulls/N/merge-async -f sha=<FULL_HEAD_SHA> -f merge_action=direct_merge
gh api --hostname <host> repos/OWNER/REPO/pulls/N/merge-async/<DETAILS_UUID>
```

PUT and GET are distinct operations. PUT answers 202 (job created, body status `pending`), 409 (a job is already pending for this PR), or 200 (PR already enqueued or merged). Read the body to distinguish these states.

Require a pending job's `details.uuid` and match `details.expected_head_sha`, `details.merge_action` and `details.merge_method` to the approved request (default method when omitted). Reject any true `details.bypass_rules`. On 202 the submitted request establishes no bypass even when the response omits this optional field. On 409, including a CLI error, the job predates this request. Require explicit false in the existing job details, using a read-only GET by UUID to verify an omitted setting. If evidence is missing or inconsistent, hold, report the job separately and send no replacement PUT. A matching 409 permits observation of the existing job and gives no credit for creating it.

Use `details.uuid` for read-back. GET by that uuid answers 200 and creates no job. Body status `enqueued` is final for that job and will not switch to `merged`: stop polling the job for merged at `enqueued` and instead read the real PR state, the queue entry, and the actual final branch (base branch, or trunk for a stack member) for the merged result. `pending` and `failed` are not merged. Queue and merge-group identity is distinct from PR head identity: bind the entry `id`, position, state, and `headCommit`/`baseCommit` OIDs plus any merge-group checks by their own identities, and never substitute merge-group check evidence for PR head check evidence or the reverse. On timeout, network error, lost or ambiguous PUT response, membership is uncertain: never retry automatically. Re-read GET by uuid when known, otherwise the PR, its queue membership, and the actual branch; if that cannot tell, hold and send no new PUT. Send a new PUT only when the read-back proves a `failed` job or no live job for the pinned PR and SHA, under new separate approval on the re-read head SHA. Confirm membership with GraphQL fields `isMergeQueueEnabled`, `isInMergeQueue`, and `mergeQueueEntry { id position state headCommit { oid } baseCommit { oid } }`, bound to the pinned head and base OIDs. Dequeue only through the provider's supported removal for that entry, under its own approval, then read membership back as gone. Queued or enqueued never proves merged: wait for the PR itself to read back merged, with the actual branch read back for a stack landing. Checked 2026-12-18 against the [GitHub merge queue docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) and the [GitHub asynchronous merge API](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously).

## GitLab merge trains

Bind the verified host with any explicit port preserved in `--hostname` (self-managed GitLab especially; do not strip it), URL-encode the project path as one segment, and bind the MR `target_branch` read back at entry to the pinned branch (after a predecessor merges and the MR retargets, re-read target branch and head SHA before entry). Then enter only with separate exact approval on the pinned IID and full head SHA, using the head SHA as the guard:

```
glab api --hostname <host> -X POST projects/<URL-ENCODED-PROJECT>/merge_trains/merge_requests/<IID> -f sha=<FULL_HEAD_SHA>
glab api --hostname <host> projects/<URL-ENCODED-PROJECT>/merge_trains/merge_requests/<IID>
```

Read the train entry back from the GET and bind its train pipeline ID and that pipeline's SHA. Train identity and its checks are distinct from MR head identity and head-pipeline checks: the train pipeline tests the train's merged result and the head pipeline tests the head, and neither substitutes for the other in either direction. On POST timeout, network error, or an ambiguous response, membership is uncertain: never repeat the POST automatically; GET the train entry and re-read the MR first, and hold if they cannot tell whether an entry exists. On failure or ejection, re-read the MR and the train entry, recompute the pinned list, and obtain new separate approval before any repeat POST, only when the read-back proves no live entry remains. In a train never proves merged: wait for the MR itself to read back merged. Checked 2026-12-18 against the [GitLab merge trains API](https://docs.gitlab.com/api/merge_trains/) and [GitLab merge train pipelines](https://docs.gitlab.com/ci/pipelines/merge_trains/).

## GitHub PR Stack landing (async PUT, policy-selected action)

Check stack membership even before landing a single PR alone, include every open predecessor, and target only the lowest eligible open member: it passes every gate at its pinned head SHA, no open member sits below it, and every lower member reads back merged. Hold at any lower member that is open and blocked, draft, or ungated, or closed unmerged; never skip it by targeting a higher member. A higher member's direct base branch is temporary stack scaffolding: bind the actual trunk from the lowest member's `.base.ref`/`.base.sha` and read native queue policy against that trunk only, never against a direct base branch. Required or selected native queue on the trunk selects `merge_action=merge_queue`; trunk policy that permits direct merge selects the direct async PUT; unknown trunk policy holds. Verify native stack capability on the pinned <host>, keeping any explicit port; github.com is the verified implementation, so absent private-host evidence blocks, and never redirect a private-host request to github.com. Never use `gh pr merge` or auto-merge for a stack member, never default to bypass, and never trial-enqueue to discover trunk policy. Prove full linear ancestry on pinned SHAs, not from equal ref names alone, repeating the ancestor check for each successive pair:

```
git merge-base --is-ancestor <TRUNK_BASE_SHA> <LOWEST_HEAD_SHA>
git merge-base --is-ancestor <LOWER_HEAD_SHA> <NEXT_HEAD_SHA>
git rev-list --merges <TRUNK_BASE_SHA>..<LOWEST_HEAD_SHA>
git rev-list --merges <LOWER_HEAD_SHA>..<NEXT_HEAD_SHA>
```

The ancestor commands prove ancestry for each successive pinned pair only; they do not prove linearity or the absence of merge commits. Claim a linear chain only when every ancestor check passes and both `rev-list --merges` ranges print nothing. Equal ref names prove neither. Land the lowest eligible open member only through the async PUT with pinned sha and no bypass, adding `-f merge_action=merge_queue` only in the required/selected-trunk case (queue section commands and PUT/GET read-back apply unchanged; do not repeat a PUT whose membership is uncertain):

```
gh api --hostname <host> -X PUT repos/OWNER/REPO/pulls/<LOWEST_ELIGIBLE_OPEN_PR>/merge-async -f sha=<FULL_HEAD_SHA> -f merge_action=merge_queue
gh api --hostname <host> -X PUT repos/OWNER/REPO/pulls/<LOWEST_ELIGIBLE_OPEN_PR>/merge-async -f sha=<FULL_HEAD_SHA> -f merge_action=direct_merge
gh api --hostname <host> repos/OWNER/REPO/pulls/<LOWEST_ELIGIBLE_OPEN_PR>/merge-async/<DETAILS_UUID>
```

Use the first PUT line only when trunk policy requires or selects the queue; use the second (`merge_action=direct_merge`) only when trunk policy permits direct merge. After an `enqueued` (final) job status, read every prefix PR itself back merged, the queue entry, and the actual trunk branch, then re-read the stack detail and each retargeted member's new `base.ref`/`base.sha`; report merged per PR, never from job status alone. Checked 2026-12-18 against [GitHub stacked pull requests](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests) and the [GitHub asynchronous merge API](https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10#merge-a-pull-request-asynchronously).

## Synthetic local rehearsal

Synthetic preview is local serial rehearsal in a disposable checkout. It is not a hosted status, grants nothing, and never runs when native policy is `required` or `unknown`.

1. Materialize only the pinned base and head objects in a disposable checkout under the SKILL.md trust rules (pinned same-repo target, or a sandbox with no credentials and no network). Never snapshot the user's uncommitted files, and never sync or auto-install dependencies for the candidate; use an already verified environment or stop.
2. Merge the pinned pair and capture the tree:

```
git merge-tree --write-tree <BASE_OID> <HEAD_OID>
```

Exit 0 is a clean merge with a resulting tree OID. Exit 1 is a content conflict: blocked, no candidate. Any other exit is an error: blocked, no candidate. Checked 2026-12-18 against [git merge-tree](https://git-scm.com/docs/git-merge-tree). `--write-tree` yields a tree OID, not a commit.
3. Materialize exactly that tree only in an empty, clean, verified disposable checkout detached at the pinned base (never the user's checkout), with repository hooks disabled for the materialization, then run the repository's actual build and test directly on those files:

```
git -c core.hooksPath=/dev/null read-tree -m -u <TREE_OID>
git write-tree
git diff --quiet
```

`git write-tree` must print exactly `<TREE_OID>` (the index is the candidate tree) and `git diff --quiet` must exit 0 (worktree files match the index); any mismatch means no candidate evidence. Never `git switch --detach <TREE_OID>`: a tree is not a commit. Do not auto-run repository hooks as candidate evidence, and do not auto-install or sync anything to make it runnable. After `read-tree`, HEAD is still the pinned base, so HEAD-sensitive checks (version stamping, anything reading `HEAD`) would see the unverified base, not the candidate. For those checks only, create an exact disposable integration commit in that checkout whose tree is `<TREE_OID>` (parent: pinned base, e.g. `git commit-tree <TREE_OID> -p <BASE_OID> -m synthetic-preview`), detach at it, verify `git rev-parse HEAD^{tree}` equals `<TREE_OID>`, and run the checks there; never push that commit, and the candidate identity remains the tree OID.
4. A candidate is fresh only when its `base_oid` equals the current pinned `base_oid` and its `head_oid` equals the item head. Record a pass only from the build and test on exactly that tree. Absent or stale evidence means prepare; pending means wait; fail or conflict means blocked.
5. Before requesting the merge path chosen for that item (ordinary merge, queue/train entry, or stack async PUT; SKILL.md approval rules apply to each), re-read the live base_oid, head, and policy and verify the tree again on the same pinned pair. A moved base makes the candidate stale: recompute on the new base and retest. A head SHA guard alone proves nothing about the base, so state only the verified base_oid read-back and never claim base race protection is unavailable from the head SHA alone. A synthetic pass satisfies no review, check, or protection gate by itself.

Keep at most one synthetic candidate in flight. An unlinked stack tested this way uses each item's direct pinned pair in turn; forge membership is never claimed from `depends_on`.

## Offline decision CLI

Load this section when building input for `python3 scripts/merge-queue.py`. It reads one JSON object from stdin and emits one JSON object on stdout. `python3 scripts/merge-queue.py --self-check` runs offline built-in checks with no stdin, provider, git, execution, or state mutation. The CLI is a pure aid: it contacts no provider, runs no git, performs no external execution, mutates no state, and grants no approval. A preview output is not approval.

### Input shape (one pinned list)

```json
{
  "provider": "github",
  "target": "github.com/owner/repo:main",
  "base_oid": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "mode": "auto",
  "native": "unavailable",
  "items": [
    {
      "id": 7,
      "head_oid": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "depends_on": [],
      "state": "ready",
      "candidate": {
        "base_oid": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "head_oid": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "tree_oid": "cccccccccccccccccccccccccccccccccccccccc",
        "result": "pass"
      }
    }
  ]
}
```

`provider` is `github` or `gitlab`. `target` is `host/owner/repo:branch` for the one actual target branch, with `host` kept exactly as verified for provider read-backs, including an explicit port when present (self-managed GitLab especially); never strip the port. `base_oid` and every `head_oid` are full SHAs. `mode` is `auto`, `native`, or `synthetic`. `native` is the caller's read-back policy: `required`, `enabled`, `unavailable`, or `unknown`. Each item `id` is a positive PR number or MR IID, unique within this list. `depends_on` lists item ids in this same list. `state` is `ready`, `pending`, `queued`, `blocked`, `failed`, `closed`, or `merged`. `candidate` is optional synthetic evidence.

Reject malformed input: wrong types or enums, missing or non-full SHAs, a non-positive or duplicate `id`, a duplicate dependency entry, a dependency on a missing id, or a dependency cycle. A candidate whose `base_oid` or `head_oid` differs from the pinned pair is stale evidence, not malformed input.

### Mode resolution

- `auto`: `required` or `enabled` native policy selects native; verified `unavailable` selects synthetic; `unknown` holds.
- `native`: `required` or `enabled` selects native; explicit `unavailable` blocks; `unknown` holds.
- `synthetic`: `required` blocks and never bypasses the queue or train; `unknown` holds; `enabled` or `unavailable` selects synthetic.

### Selection

Order items dependency-first, with user order preserved among independent roots; the whole list stays pinned for the run. An empty list is no work. Skip items that read back `merged`; a merged predecessor satisfies a dependency, a `closed` one never does. A closed, failed, blocked, or unresolved predecessor holds its dependents. Independent items may continue only when no earlier active candidate or in-flight native entry blocks them; if every remaining item is held, report the earliest held item as blocked. If all items are merged, report complete.

For the selected item:

- Native path: `ready` yields `preview-enqueue` only when the provider matches the resolved native mechanism. `pending` or `queued` yields `wait`: never duplicate an enqueue, and never convert a live native entry into a synthetic approval. `blocked`, `failed`, or `closed` yields `blocked`.
- Synthetic path: `queued` yields `wait` on the same no-conversion rule. `pending` yields `wait`. `blocked`, `failed`, or `closed` yields `blocked`. For a `ready` item: absent or stale candidate yields `prepare`; a fresh `pending` candidate yields `wait`; a fresh `fail` candidate yields `blocked`; a fresh `pass` candidate yields `preview-merge`. Only one synthetic candidate may be in flight, so an earlier pending or fresh-pass candidate is the selection until it resolves.

### Output

One JSON object carrying `provider`, `mode`, `decision`, `reason`, `target`, and `base_oid`, plus `item_id` and the selected `head_oid` when an item applies, and `tree_oid` only for a synthetic `preview-merge`. Decisions are `prepare`, `wait`, `blocked`, `preview-enqueue`, `preview-merge`, `complete`, and `empty`. Exit 0 for every decision, including a held one. Exit 2 for malformed input, which never yields a preview decision. Field names are the contract; no exact-output example is normative.

The parent still verifies actual live identities, dependencies, tree, eligibility, policy, changes, and input receipts before acting, and every enqueue, merge, dequeue, or auto-merge enablement still needs separate per-operation approval plus read-back. The CLI never reads provider state for itself, so stale or moved pins must be re-read and recomputed by the parent and fed back as a newly pinned list.
