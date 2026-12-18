---
name: atomic-issues-prs
description: 'Use when the user says "atomic PRs" or requests splitting a body of work into atomic issues and pull requests or merge requests, with one concern per unit. Not for single-change pushes or uncommitted local-only commits.'
---

# Atomic issues and PRs

This skill runs only on explicit human invocation. Split a body of work into issues and pull requests (or merge requests on GitLab) that are each one concern, independently reviewable, and independently revertible. Every issue, PR, MR, comment, and push is a remote write. Show the complete plan and wait for explicit approval before the first remote write.

## Step 1: Verify forge, auth, target, and contribution rules

1. Select the forge (GitHub or GitLab) from the verified request URL or repository remote (`git remote -v`). Never guess GitHub. Stop and ask if the forge is ambiguous. Record the verified host from that URL or remote, including a self-managed host or port when present. Never assume `github.com` or `gitlab.com` when the remote or request uses another host. Stop before any repo-scoped call if host, forge, and remote disagree.
2. Validate the repository selector before any repo-scoped call:
   - GitHub `OWNER/REPO`: matches `^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$`.
   - GitLab `GROUP/PROJECT`: non-empty slash-separated path with no whitespace or control characters.
3. Verify authentication:
   - GitHub: run `gh auth status`. If unauthenticated, stop and ask the user to run `gh auth login`. Run `gh api user --jq .login`; if the user named an account and it differs, stop.
   - GitLab: run `glab auth status --hostname <host>` using the verified host (never assumed `gitlab.com`). If unauthenticated, stop and ask the user to run `glab auth login --hostname <host>` with `api` and `write_repository` scopes. Never set `GITLAB_TOKEN=$CI_JOB_TOKEN`.
   - Verify the authenticated account against the verified host and record it as the actor. The `gh auth status` or `glab auth status --hostname <host>` entry must name the verified host, and the forge user lookup for that host must return the actor login. If the user named an actor and the authenticated login differs, stop. Never proceed under a different account, and never switch accounts to bypass a refusal.
4. Resolve the canonical target and permission mode:
   - Pick `upstream` when present, else `origin`.
   - GitHub: first run `gh repo view <slug> --json nameWithOwner,parent` to resolve the canonical slug. A non-null `parent` sets the canonical slug to `parent.nameWithOwner`; otherwise the canonical slug is that repo itself. Then run `gh repo view <canonical-slug> --json viewerPermission,defaultBranchRef` on the resolved `<canonical-slug>` (not the fork) to record `defaultBranchRef` and check permission. `viewerPermission` of `ADMIN`, `MAINTAIN`, or `WRITE` on the canonical repo selects direct mode; anything else selects fork mode.
   - GitLab: first run `glab repo view <project> -F json` to resolve the fork source. A non-null fork source sets the canonical project to that source path; otherwise the canonical project is that project itself. Then run `glab repo view <canonical-project> -F json` on the resolved `<canonical-project>` (not the fork) to record `default_branch` and its access level. Developer or higher on the canonical project selects direct mode; anything else selects fork mode.
   - A plain fork behind upstream (shared merge base) is not ambiguous. Stop and ask only on genuine ambiguity (multiple non-`origin` candidates with no `upstream`, fork source disagreeing with `upstream`, or no common merge base).
5. Resolve the push URL once by URL, not remote name:
   - Direct mode: `https://github.com/<canonical-slug>` (GitHub) or `https://<host>/<canonical-project>` (GitLab).
   - Fork mode: `https://github.com/<login>/<repo>` (GitHub) or `https://<host>/<fork-path>` (GitLab). If `origin` points to a fork owned by neither the canonical owner nor the authenticated login, print a non-blocking warning. Create the fork only after Step 4 approval (`gh repo fork <canonical-slug> --clone=false` or `glab repo fork <canonical-project> --clone=false`). This fork push is the only non-origin push in these skills.
6. Read the target repository contribution rules before cutting or drafting: check `CONTRIBUTING.md`, `.github/` or `.gitlab/` issue and PR/MR templates, and recent commit or branch naming conventions.

Finish condition: forge, verified host, authenticated actor login, canonical target, default branch, direct or fork mode, push URL, and repository contribution rules are recorded with zero ambiguity.

## Step 2: Cut, order, and verify atomic units

A unit is atomic only if it passes all three checks:
- One reason to change: one mechanism, bug fix, or contract change.
- Builds and passes on its own: typecheck, lint, and tests pass on the unit's own committed tree.
- Independently revertible: reverting the unit leaves the tree building and working.

Run this decision test on every pair of candidate units A and B:
- Split test: if reverting A leaves B working and useful, or A and B have different reasons to change, keep them as separate units.
- Merge test: if neither A nor B builds or passes its own gate without the other (for example, a signature change and its callers), merge them into one unit.

Apply these cutting rules:
- Cut by mechanism or contract, never by file type (such as code in one PR and tests in another) and never by day or edit chronology.
- Keep tests that prove a behavior or fix in the same unit as the code they prove.
- Put a standalone rename, lint, or formatting sweep in its own mechanical unit. Keep formatter changes strictly required by a repair inside the unit that caused them.
- Apply a countable size check: more than 400 changed non-generated lines or more than 10 changed files triggers a split check. Size never beats atomicity. If one mechanism or contract requires more lines or files, keep it whole and add reviewer guidance in the PR body separating core files from mechanical or generated files.

Set order and base for each unit:
- Default to independent units based on `<default>`.
- Use a stacked chain only when unit B cannot build or pass without unit A and the user has approved that stack in the Step 4 preview. Otherwise every unit targets `<default>`.
- In direct mode, a dependent unit targets its prerequisite unit's already pushed branch (`<parent-branch>`).
- In fork mode, cross-fork stacking cannot be expressed on GitHub or GitLab. Flatten the dependent unit onto `<default>`, include the prerequisite content needed for it to work, and prefix the PR/MR body with a warning naming the prerequisite unit and stating that the dependency was flattened.

Build and prove each unit locally before any remote write:
- Preserve the full starting snapshot before extracting units (committed blobs for committed mixed input; full working-tree snapshot for dirty input). Never re-stage a dirty tree, which lets later units swallow earlier diffs.
- Commit each unit into its own self-contained commit, using the `commit` skill's rules (no AI attribution, named-file staging, message file), on its intended parent boundary.
- Make that commit the publication commit: its parent is the unit's resolved base, so Step 5 can point a branch at it without replaying it. A cherry-pick or rebase after approval records a new commit with a new SHA and voids the approval.
- Run the repository's native typecheck, lint, and relevant tests on each unit's own committed tree. A green dirty union never proves an individual unit is green.

Finish condition: every unit passes the atomic test, has a verified full commit SHA (complete OID, never a short SHA), passes its own gate on its own committed tree, and sits in an acyclic dependency order with a known base.

## Step 3: Route linkage and draft standalone bodies

Route each unit to issue plus PR/MR or PR/MR only:
- Behavior-affecting units get one issue plus one linked PR/MR by default.
- Mechanical units (refactors, renames, formatting sweeps, inert cleanup) get a PR/MR only.
- Honor explicit user overrides: a shared tracking issue for the whole series, PR-only with no issues, or per-unit overrides.

Choose the closing keyword by linkage shape:
- One issue per unit: append `Closes #N` to the PR/MR body so merge closes the issue on both GitHub and GitLab.
- One shared tracking issue across multiple PRs/MRs: use `Part of #N` or `Refs #N` in each PR/MR body so early merges do not close the tracking issue.

Draft bodies so each item stands alone and follows any repository template found in Step 1. Issue and PR numbers do not exist yet, so draft bodies with placeholders (`#M` / `!M` for the linked PR/MR, `#N` for the linked issue) to be filled with real numbers during Step 5:
- Issue body: problem or behavior change, scope, dependency line (`Depends on #<M>` or `Depends on !<M>`) when dependent, and reference to the linked PR `#M` or MR `!M`.
- PR/MR body: summary of what changed and why, verification commands run and their results, dependency line (`Depends on #<M>` or `Depends on !<M>`) and stack order when stacked, fork-flattening warning when flattened in fork mode, reviewer guidance separating core files from mechanical or generated files when over the size threshold, and the `Closes #N` or `Part of #N` line when linked to an issue. When the unit changes visible behavior or structure, include the evidence section that `commit-push-pr` step 7 selects, and its validation note.

Finish condition: every unit has a finalized routing, title, branch name, base, head, and drafted body with number placeholders ready for preview.

## Step 4: Preview and obtain explicit approval

Present the complete remote-write plan before creating a fork, pushing a branch, or opening an issue or PR/MR:
- Verified host, forge, authenticated actor login, canonical target, mode (direct or fork), and push URL, with full base and head OIDs for every unit.
- Duplicate scan result for existing branches, PRs/MRs, and issues, checked across all pages or cursors until exhausted, with pagination marked complete or incomplete. If pagination is missing a continuation, truncated, or otherwise incomplete, that existence decision is unverified: refetch every remaining page before previewing creation for the affected unit. Never treat a first page as proof that no duplicate exists.
- Whether a fork must be created.
- Every unit in dependency order: routing (issue plus PR/MR, shared tracking issue, or PR/MR only), title, branch, base, head, dependency, full commit SHA, and full drafted body with placeholders.

Wait for explicit user approval.
- Approval is recorded per enumerated write in the preview: each fork creation, branch push, issue creation, PR/MR creation, and body edit needs its own exact action, verified host, target, branch or ref, base, full commit SHA, title, and body listed in the preview. The only change allowed without fresh approval for that write is filling the `#M` / `!M` / `#N` placeholders with created numbers.
- If any unit, body (beyond filling placeholders), commit SHA, target, or base changes before or during execution, stop, re-preview, and wait for fresh approval.
- A timeout, cancellation, silence, preselected answer, advisor recommendation, passing check, or approval of an earlier head, payload, target, or action is never consent. On a timeout or cancellation, make no write and re-present the exact preview only if the user wants to proceed. Treat the preview as an enumerated list of separate writes (fork creation, branch push, issue creation, PR/MR creation, body edit, rename or replacement where applicable): approval of one enumerated write never covers a write that was not enumerated, and never covers a changed action, destination, or payload.

Finish condition: explicit user approval is recorded for each enumerated write in the exact previewed plan, and current commit SHAs still match the preview.

## Step 5: Publish units in dependency order

If fork mode requires creating the fork, run the approved fork command first and confirm the fork exists. If the plan uses one shared tracking issue, create it next from its approved body, capture `#N`, and use `Part of #N` (or `Refs #N`) in each PR/MR body. Immediately before that write, re-verify actor and verified host against the preview. If fork creation output is ambiguous or times out, query the exact fork target (owner and repository under the verified host) and read it back before any retry.

For each unit in dependency order:
1. Create the branch at the approved unit commit, whose parent is the resolved base (`<default>` for independent or fork-flattened units; the parent unit's commit for direct stacked units):
   `git rev-parse --verify --quiet refs/heads/<branch>` must fail (stop if it exists), then `test "$(git show -s --format=%P <unit-commit>)" = "$(git rev-parse <base-ref>)"` must pass, so the unit commit has exactly one parent and that parent is the resolved base tip, then `git switch -c <branch> <unit-commit>`. If the check fails, stop, rebuild the unit commit on the base, and return to Step 4 for a fresh preview.
   Immediately before creating the branch, re-resolve the base and the approved head to full OIDs and re-check actor, verified host, and remote branch state. On any drift from the preview, stop and return to Step 4. Then confirm `git rev-parse HEAD` equals the approved full SHA, that the branch diff against its base equals the approved unit diff, and re-run the unit gate on the branch. On mismatch or gate failure, stop before push.
2. Push to the resolved push URL:
   `git push --no-follow-tags <push-url> <branch>:refs/heads/<branch>`
   Never push to the default branch or any protected branch. Push only the approved unit branch ref, with no force flag, no `--force`, no `--force-with-lease`, and no rewrite of published history. Before pushing, resolve the remote tip with `git ls-remote <push-url> refs/heads/<branch>` and classify it by full OID: absent is new, equal to the approved head skips the push and reuses the ref, and an ancestor of the approved head is fast-forward. Remote-ahead or diverged stops the push for reconciliation and fresh preview; never rewind it. Push with that explicit refspec only.
3. Open the PR or MR from a body file:
   Before creating, search across all pages or cursors for an existing PR/MR with the same head and base, including the fork owner in fork mode. If one exists, read it back and reuse it; never create a second PR/MR for the same head. If creation output is ambiguous, times out, or the response is lost, query the exact target by head and base and verify the branch ref directly before any retry; never assume success or failure from the lost response.
   - GitHub: `gh pr create --repo <canonical-slug> --title "<summary>" --body-file <tmp>` with `--base <parent-or-default> --head <branch>` (direct) or `--base <default> --head <fork-owner>:<branch>` (fork). Capture `#M`.
   - GitLab: `glab mr create --repo <canonical-project> --title "<summary>" --description-file <tmp> --source-branch <branch> --target-branch <parent-or-default> -y`, adding `--head <fork-path>` in fork mode. Capture project-scoped IID `!M` (never global id).
4. If the unit is routed to its own issue, create the issue from a body file referencing `#M` or `!M`:
   Before creating, search across all pages or cursors for an existing issue for this unit by title and linked head. If one exists, read it back and reuse its number; never create a duplicate. If creation output is ambiguous or times out, query the exact repository and title before any retry.
   - GitHub: `gh issue create --repo <canonical-slug> --title "<summary>" --body-file <tmp>`. Capture `#N`.
   - GitLab: `glab issue create --repo <canonical-project> --title "<summary>" --description-file <tmp> -y`. Capture project-scoped IID `#N`.
5. If an issue was created in substep 4, append `Closes #N` to the existing PR/MR body file and update the PR/MR (never overwrite the body with only `Closes #N`):
   - GitHub: `gh pr edit <M> --repo <canonical-slug> --body-file <amended-tmp>`.
   - GitLab: `glab mr update <iid> --repo <canonical-project> --description-file <amended-tmp> -y`.
6. Read back the created PR/MR (`gh pr view <M> --json url,title,body,state,headRefOid,baseRefName`, or `glab mr view <iid> -F json`). Confirm the state is `OPEN` or `opened`, the full head OID matches the approved full SHA and the pushed remote branch tip verified directly by full ref (for example `git ls-remote <push-url> refs/heads/<branch>`), because forge counters may lag and a closed PR/MR may retain an old head, and base and body match the preview apart from filled placeholders. Then emit the URLs and advance. Treat any truncated listing, missing compare result, or incomplete page set in this read-back as unverified, not as success.

Renamed head predecessor (GitHub): if renaming a PR head branch closes the predecessor PR, never reopen it. Renaming the branch and opening the replacement are new writes with a changed branch name, so stop, preview the exact rename and replacement (repo containing the head branch, old and new branch names, same base, same full head OID, replacement body with `Supersedes #<old>`, and the exact comment text for the closed predecessor), and wait for fresh approval. When approved, use `POST /repos/{owner}/{repo}/branches/{branch}/rename` with body `{"new_name": "<new>"}` on the repo containing the head branch, URL-encoding slashes in the branch path (for example `research%2Ftopic`); push access is required and the rename completes in the background, so wait until the old ref is absent and the new ref resolves to the old full head OID. Then run the exhaustive existing-PR check, open the replacement from the renamed branch into the same base carrying the approved description plus the `Supersedes #<old>` line, comment on the closed predecessor linking the replacement, and record the predecessor as superseded. If the new ref OID differs from the old head OID, stop before creating the replacement.

When an early unit in a stacked chain changes after review:
1. Update and verify the early unit on its own branch first.
2. Rebuild each downstream unit locally on the updated prerequisite branch in dependency order and re-run each downstream gate on its rebuilt tree. If a downstream branch is already published, do not push the rebased history: keep the published branch intact, carry only the repair delta as new additive commits on its published full head when that reaches the intended tree and passes its gate, and otherwise stop and report the unit blocked. If a downstream branch is not yet published, its rebased commit carries a new full SHA.
3. Preview the updated full SHAs and any changed bases, bodies, destinations, or branch names, and wait for explicit approval before pushing any changed write. Never force-push, including `--force-with-lease`, and never rewrite published history; classify every downstream destination by full OID as equal, new, or fast-forward before pushing, and hold remote-ahead or diverged refs for reconciliation under fresh preview. If a published branch cannot advance without rewriting history, stop and ask the user how to proceed, leaving published units in place.

Finish condition: every approved unit is published with verified remote base, head, body, and URLs.

## When it fails

| Signal | Response |
|---|---|
| Unit cannot stand alone | Merge it with its required partner or reorder it as a dependent unit. Never publish a unit that fails to build or pass on its own. |
| Cycle between units | Merge the cyclic units into one atomic unit, or extract the shared contract into a prerequisite unit both depend on. Stop and report if neither is possible. |
| Unit fails its own gate | Stop before publishing that unit. Fix or drop the unit and re-verify on its own committed tree. Never rely on a green dirty union. |
| Unauthenticated | Stop before any mutation; ask the user to run `gh auth login` or `glab auth login --hostname <host>`. |
| Ambiguous forge or upstream | Stop and ask the user for the exact forge and target repo or project. Make no mutation. |
| Insufficient permission with no fork path | Stop; report the canonical target and missing permission. Make no mutation. |
| Rate-limit, abuse-restriction, or policy error | Stop immediately. Do not retry to bypass, switch transports, or rewrite content to evade push protection. Report the exact error and what was already published. |
| Push rejected | Report the rejection, branch, and URL. Do not force-push. Leave prior published units in place. |
| Partial publish failure mid-loop | Keep already published units in place. Report every unit's status (published URL or exact failure) and mark the run incomplete. |
| Approval timeout, cancellation, or ambiguous write result | Make no write on a timed-out or cancelled approval. For a lost or ambiguous push, fork, issue, or PR/MR creation response, inspect the exact target first (full-ref `ls-remote`, PR/MR by head and base, issue or fork by exact owner, repository, and title, across all pages), read it back, and reconcile before any retry. Retry only after confirming absence; never post a duplicate. |
| Pagination incomplete or listing truncated | Stop the existence or duplicate decision. Fetch every remaining page or cursor until exhausted and report coverage unverified until complete. |
| GitHub head branch renamed and predecessor PR closed | On GitHub, never reopen the predecessor. Confirm the new ref full OID equals the old head OID and the old ref is gone, then publish the linked replacement under fresh approval of the exact rename and replacement writes, comment on the closed predecessor, and record it as superseded. |
| Remote-ahead or diverged destination | Stop. Do not rewind, force-push, or refresh a lease. Reconcile from the current remote full OID under a fresh preview and leave prior published units in place. |
| Default or protected destination | Stop before any push. This skill pushes only approved unit or topic branches; base branches are targets, never push destinations. |

## What to hand back

Report per unit: verified host, actor, routing, branch, base full OID, head full OID, push URL, PR/MR number (IID on GitLab) and URL, issue number and URL when filed, superseded predecessor number when a renamed head produced a replacement, and status (`published` or exact failure). Name any unit held for pagination, drift, approval, or history-preservation reasons instead of reporting it as published.
