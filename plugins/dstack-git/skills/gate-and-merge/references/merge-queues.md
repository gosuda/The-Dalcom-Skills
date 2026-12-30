# Merge queues, trains, stack landing, and synthetic preview

Load when branch queue/train policy is `required`, `enabled`, or `unknown`, when landing a GitHub PR Stack member or GitLab merge train entry, when running synthetic `git merge-tree` rehearsal, or when feeding `scripts/merge-queue.py`. Every mutating operation still requires its own current-turn human approval and read-back (`SKILL.md`).

## 1. Bind final target policy first

Bind verified `<host>` (preserving custom ports in `--hostname`/`--host`, remotes, and URLs), target repo/project, and final target branch (PR base, MR `target_branch`, or stack trunk = lowest member's `.base.ref`; never a stack child's temporary direct base). Separate final branches require separate runs.
- Policy states: `required`, `enabled`, `unavailable`, or `unknown` (hold; never trial-enqueue or merge to probe policy; plain auto-merge != queue/train membership).

## 2. GitHub native merge queue and PR Stack landing

Checked 2026-12-18 (`docs.github.com` merge queues, stacked PRs, REST `merge-async` `2026-03-10`). Require current-turn approval on pinned PR + full head SHA with zero bypass flags. Select `merge_action=merge_queue` when final branch/trunk requires or selects queue, `merge_action=direct_merge` only when trunk policy permits direct merge (never omit `merge_action`, never use `gh pr merge` or auto-merge on stack members, and hold on `unknown` or unverified private-host stack capability without redirecting to `github.com`).

For stacks, check membership before even single-PR landings, include all open predecessors, target only the lowest eligible open member (holding if any lower member is blocked/draft/ungated/closed-unmerged), and prove SHA linearity across every consecutive pair (ref-name equality is insufficient):

```sh
git merge-base --is-ancestor <TRUNK_BASE_SHA> <LOWEST_HEAD_SHA>
git merge-base --is-ancestor <LOWER_HEAD_SHA> <NEXT_HEAD_SHA>
git rev-list --merges <TRUNK_BASE_SHA>..<LOWEST_HEAD_SHA>
git rev-list --merges <LOWER_HEAD_SHA>..<NEXT_HEAD_SHA>
```

Both `rev-list --merges` ranges must be empty. Execute and read back:

```sh
gh api --hostname <host> -X PUT repos/OWNER/REPO/pulls/N/merge-async -f sha=<FULL_HEAD_SHA> -f merge_action=<merge_queue|direct_merge>
gh api --hostname <host> repos/OWNER/REPO/pulls/N/merge-async/<DETAILS_UUID>
```

- PUT returns `202` (`pending` job with `details.uuid`), `409` (pre-existing job: GET by UUID to verify `bypass_rules == false`, observe only without claiming creation, hold on mismatch), or `200` (already enqueued/merged). Require matching `expected_head_sha`, `merge_action`, `merge_method`, and non-true `bypass_rules`.
- `enqueued` is job-final and never flips to `merged`: confirm membership via GraphQL `isMergeQueueEnabled`, `isInMergeQueue`, `mergeQueueEntry { id position state headCommit { oid } baseCommit { oid } }` (keeping merge-group checks separate from PR head checks), then confirm actual `MERGED` state on the PR(s) and trunk + retargeted child `base.ref`/`base.sha`.
- On PUT timeout/ambiguity, never auto-retry: GET by UUID / PR / queue / branch first, holding unless `failed` or absent is proven (re-entry requires fresh approval on re-read SHA; dequeue requires separate approval + removal read-back).

## 3. GitLab merge trains

Checked 2026-12-18 (`docs.gitlab.com/api/merge_trains/`). Preserve explicit `<host>` port, URL-encode `GROUP%2FPROJECT`, re-read `target_branch` + head SHA after predecessor retargets, and enter under current-turn approval:

```sh
glab api --hostname <host> -X POST projects/<URL-ENCODED-PROJECT>/merge_trains/merge_requests/<IID> -f sha=<FULL_HEAD_SHA>
glab api --hostname <host> projects/<URL-ENCODED-PROJECT>/merge_trains/merge_requests/<IID>
```

Track train pipeline ID/SHA separately from MR head pipeline checks. On uncertain POST, GET train entry + MR without auto-retrying; on ejection/failure, re-read, recompute, and obtain fresh approval. Report `merged` only when the MR itself reads back merged.

## 4. Synthetic local rehearsal (`git merge-tree`)

Local serial preview only (grants no authority; forbidden when native policy is `required` or `unknown`; at most one candidate in flight):
1. Fetch pinned `<BASE_OID>` and `<HEAD_OID>` into a clean disposable checkout detached at `<BASE_OID>` (sandboxed if untrusted; never touch user checkout or auto-install deps).
2. Compute `TREE_OID=$(git merge-tree --write-tree <BASE_OID> <HEAD_OID>)` (`0` = clean tree OID, `1` = conflict -> blocked, other = error -> blocked).
3. Materialize without hooks: `git -c core.hooksPath=/dev/null read-tree -m -u <TREE_OID>`, requiring `git write-tree` == `<TREE_OID>` and `git diff --quiet` exit `0` (for `HEAD`-sensitive builds only, create disposable `git commit-tree <TREE_OID> -p <BASE_OID> -m synthetic-preview`, detach at it, then verify `git rev-parse HEAD^{tree}` == `<TREE_OID>`; never push it).
4. Run repo build + tests on `<TREE_OID>`. Re-read live `base_oid`, `head_oid`, and policy right before merge/enqueue; any base move stales the candidate and requires recomputation + retest.

## 5. Offline decision CLI (`python3 scripts/merge-queue.py`)

Pure offline stdin-JSON -> stdout-JSON helper (`--self-check` supported; zero network/git/state side effects; preview != approval).

Input (`target` preserves host:port; full 40-hex SHAs; `mode`: `auto|native|synthetic`; `native`: `required|enabled|unavailable|unknown`; unique positive item `id`; acyclic `depends_on` within list; `state`: `ready|pending|queued|blocked|failed|closed|merged`; optional `candidate` with `base_oid`, `head_oid`, `tree_oid`, `result: pass|fail|pending` where mismatched SHAs mark stale evidence rather than malformed input; malformed inputs exit `2`):

```json
{
  "provider": "github",
  "target": "github.com/owner/repo:main",
  "base_oid": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "mode": "auto",
  "native": "unavailable",
  "items": [{"id": 7, "head_oid": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "depends_on": [], "state": "ready"}]
}
```

- Mode resolution: `auto` -> native on `required`/`enabled`, synthetic on `unavailable`, hold on `unknown`; `native` -> blocks on `unavailable`, holds on `unknown`; `synthetic` -> blocks on `required`, holds on `unknown`, synthetic on `enabled`/`unavailable`.
- Selection & output (exit `0`): dependency-first preserving root order; `merged` satisfies deps (`closed`/`failed`/`blocked` holds dependents; at most one in-flight synthetic candidate). Emits `{provider, mode, decision, reason, target, base_oid, item_id?, head_oid?, tree_oid?}` where `decision` is `prepare`, `wait`, `blocked`, `preview-enqueue`, `preview-merge`, `complete`, or `empty`.
