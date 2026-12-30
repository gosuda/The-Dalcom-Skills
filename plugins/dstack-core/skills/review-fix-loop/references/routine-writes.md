# Routine writes

Explicit requests to push, open/update a PR or MR, or resolve hosted feedback authorize their routine steps without extra prompts. Local, advice, summary, and review-only tasks never mutate remotes; passive matches, configured remotes, or contributor comments grant nothing.

| Request | Routine scope | Stop before |
|---|---|---|
| Push | Verify and fast-forward non-default, unprotected feature ref | Opening PR/MR |
| Open/update PR or MR | Push feature ref if needed, create/update, read back | Unrequested edits or landing |
| Draft/ready/label/stack link | Apply only the named metadata change and read back | Other metadata or landing |
| Reply to feedback | Post reply in original discussion and read back | Code edits or resolving thread |
| Resolve hosted feedback | Push verified fixes, reply with SHA/evidence, resolve addressed open threads after read-back | Closing issues or merging |

Only the parent writes. Before every write, verify actor, host, source/target projects, permissions, refs, full OIDs, all duplicate pages, and provider pacing. Rebind and reverify on drift; inspect destination state before retrying a lost response. Leave disputes and unanswered questions open.

## After a merge

Never push to, reopen, or recreate a merged head. On requested PR/MR delivery, hosted repair, or repair watch (never local, read-only, preview, metadata-only, reply-only, or push-only runs):
1. Confirm actual merge from forge state (stop on closed-unmerged or unknown).
2. Fetch current target-branch tip and reproduce surviving defects against it; stop if none remain.
3. Paginate open follow-up PRs/MRs; reuse and fast-forward one verified writable match, or hold on ambiguity/conflict.
4. Otherwise branch `followup/pr-<N>-review` (`followup/mr-<IID>-review`) from the target tip with proven residual fixes only, pass gates, open `Follow-up for #N` / `!IID` linking the original, read back URL/OIDs, and cite them in replies without auto-merging or altering frozen queues.

## GitHub branch protection

Verify destination protection immediately before every GitHub push (block `main` and default branch; never infer from admin role or HTTP errors):
1. Bind `PUSH_HOST`, `PUSH_OWNER`, `PUSH_NAME` from push URL and check `gh repo view "$PUSH_HOST/$PUSH_OWNER/$PUSH_NAME" --json id,nameWithOwner,defaultBranchRef,visibility,isFork,viewerPermission`.
2. Private non-fork `github.com` `ADMIN` shortcut: GraphQL `branchProtectionRules(first:1)` and `rulesets(first:1, includeParents:true)` with `totalCount == 0`, `hasNextPage == false`, and zero errors clears rulesets/patterns.
3. Full check: existing branches require `GET /repos/{owner}/{repo}/branches/<encoded>` (`commit.sha == expected`, `protected == false`). Unless cleared in step 2, require empty `/rules/branches/<encoded>`, inspect all `/rulesets` pages/details (blocking any matching non-`disabled` rule including `evaluate`), and for new branches paginate GraphQL `branchProtectionRules(first:100)` verifying `totalCount` distinct IDs with zero pattern matches.

## Escalate critical decisions

Require separate current-turn user `yes` via `askme` (actor, repo, refs, exact OIDs, impact, recovery) before merging, enqueuing, enabling auto-merge, or an explicitly requested force-push (`--force-with-lease` included; never escalate a rejected routine push). Require separate approval before creating forks, disclosing external assessments, changing credentials/access, spending, deploying, or releasing.
