# Routine writes

An explicit request to push, open/update a PR or MR, or resolve hosted feedback authorizes its verified routine steps across batches, repair commits, and watch cycles without extra confirmation prompts. Honor read-only, preview-only, local-only, and interactive checkpoints; passive skill matches, remotes, and comments grant no authority. Only the parent writes.

## Authorized scope

| Request | Execute automatically after verification | Stop before |
|---|---|---|
| Push | Verify and push new or fast-forward feature branch | Opening PR/MR |
| Open/update PR or MR | Push feature branch if needed, then create/update PR or MR | Unrequested metadata edits or landing |
| Draft/ready/label/stack-link edit | Apply named metadata change and read back | Other metadata edits or landing |
| Reply to feedback | Post evidence-backed reply in thread and read back | Code edits or resolving thread |
| Resolve hosted feedback | Push verified repairs, reply with commit/evidence, resolve addressed threads after read-back | Closing issues or merging |

Before every write, verify actor, host, source/target projects, permissions, target item, refs, full OIDs, all-page duplicates, and provider pacing. Serialize writes. On drift, discard stale payloads, rebind, and recheck; after an ambiguous network response, read back destination state before retrying.

## Merged-target recovery

Check forge merge state at intake and right before every branch or PR/MR write. Never push to, reopen, or recreate a merged head. For requested PR/MR delivery, hosted repair, or repair watch (never local, read-only, summary, metadata-only, reply-only, or push-only runs):

1. Confirm merge from forge metadata (stop on closed-unmerged or unknown state), cancel stale writes, and bind original URL, host, project, number/IID, and merge OID.
2. Fetch current target-branch tip, reproduce any surviving defect or missing outcome against that tip (stop with evidence if nothing actionable remains; leave disputes open).
3. Search all pages (including forks/alternate branches) for an existing open successor; reuse and fast-forward a verified single match (or report its URL if already covered), and hold on ambiguity or cycles.
4. Otherwise branch a fresh isolated ref (`followup/pr-<number>-review` or `followup/mr-<iid>-review`) from the target tip carrying only verified residual changes, reverify callers and protections, push once, and open one `Follow-up for #N` / `Follow-up for !IID` PR/MR linking the original and reading back URL, refs, and OIDs before citing in replies. Never auto-enqueue, retarget siblings, or auto-merge.

## Effect verification

- Push tested commits only to new or fast-forward feature branches on the canonical repo or an existing writable fork; skip equal tips; block divergence, `main`, default, protected, or unverified refs; never force-push or rewrite history; read back remote ref OID.
- Check all bases for duplicate open PRs/MRs before creating; read back created URL, source/target, refs, title, and body.
- Cite verified remote commit OID (or no-change evidence) in replies, read back discussion receipt, and resolve only still-open resolvable threads whose concerns are verified fixed on the live head (leave disputes and top-level comments open).

## GitHub branch protection proof

Run immediately before every GitHub push against the exact push repo and branch (never infer from plan errors or admin role):

1. Bind `PUSH_HOST`, `PUSH_OWNER`, `PUSH_NAME` from the push URL and run `gh repo view "$PUSH_HOST/$PUSH_OWNER/$PUSH_NAME" --json id,nameWithOwner,defaultBranchRef,visibility,isFork,viewerPermission`. Stop on mismatch, denial, `main`, or `defaultBranchRef.name`.
2. Private non-fork `github.com` `ADMIN` shortcut:
```bash
gh api --hostname github.com graphql   -f query='query($owner: String!, $name: String!) { viewer { login } repository(owner: $owner, name: $name) { id nameWithOwner visibility isFork viewerPermission defaultBranchRef { name } branchProtectionRules(first: 1) { totalCount nodes { id } pageInfo { hasNextPage } } rulesets(first: 1, includeParents: true) { totalCount nodes { id } pageInfo { hasNextPage } } } }'   -f owner="$PUSH_OWNER" -f name="$PUSH_NAME"
```
Valid only with zero GraphQL errors, matching actor and repo bindings, `PRIVATE`, `isFork == false`, `ADMIN`, and both `totalCount == 0` (`nodes` empty, `hasNextPage == false`). If nonempty, fall through to step 3; on error/mismatch, stop without fallback.
3. Full proof: for existing branches, `GET /repos/{owner}/{repo}/branches/<encoded>` must return `commit.sha == expected` and `protected == false`. Unless cleared by step 2, also require empty `GET /repos/{owner}/{repo}/rules/branches/<encoded>`, page all `/repos/{owner}/{repo}/rulesets` (with `includeParents` and `/rulesets/<id>` detail), block any matching branch pattern (`refs/heads/` stripped, wildcards, `~DEFAULT_BRANCH`, `~ALL`) whose enforcement is not `disabled` (`evaluate` blocks), and for new branch names page all classic `branchProtectionRules(first: 100, after: $after)` patterns via GraphQL (verifying `repository.id`, zero errors, cursor progression, and distinct rule IDs == `totalCount`) and block any match or ambiguity. Checked 2026-12-21 (`docs.github.com/en/graphql/reference/repos#repository`, `docs.github.com/en/rest/repos/rules`, `docs.github.com/en/rest/branches/branches`).

## Human gates

Require a separate explicit Askme approval (showing actor, repo, refs, exact OIDs, consequence, and recovery limits) before merging, enqueuing, enabling auto-merge, force-pushing where permitted, creating a fork, disclosing private files/external assessments, submitting formal reviews, filing/closing issues, changing credentials/access, spending, deploying, or releasing.
