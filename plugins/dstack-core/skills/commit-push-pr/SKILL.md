---
name: commit-push-pr
description: 'Use when asked to commit and push a feature branch, open or update a pull request or merge request, add review evidence to a PR body, or reshape and annotate a pull request for review. Not for direct pushes to the checked-out non-default branch without a PR: use commit-push-current.'
---

# Commit, push, and open the pull request

Commit the working tree on a feature branch, optionally reshape local commit history for reviewers, compose a risk-oriented title and body with review evidence, push to `origin`, and open or update a GitHub pull request (`gh`) or GitLab merge request (`glab`).

## Modes and boundaries

Five execution shapes live here:

- `pull-request` (default): commit, optional local review reshape, verify, attach evidence, push, and create or update one PR (`gh`) or MR (`glab`).
- `no-pull-request`: commit, verify, and push the feature branch; stop after the push.
- `description-only`: map risk, pick review evidence, and draft a review-ready title, body, and reviewer order without committing or mutating remotes (applied only when asked).
- `description-update`: refresh an existing PR or MR body after explicit approval, without committing or pushing.
- `review-prep` (local only): annotate and optionally reshape local commits on a named branch for review with zero remote writes and no push.

Stacks are opt-in only when the user explicitly asks for stacked PRs or MRs; never propose a stack for one logical change. From detached HEAD or the default branch, create a feature branch for publication. Never push to the default branch. A request to push the checked-out non-default branch with no pull request belongs to `commit-push-current` (user only): stop before any commit, name `commit-push-current` for the user to invoke, and change nothing. Watching CI, approvals, or review threads belongs to `watch-and-repair-pr`. A request to split one body of work into several issues or PRs belongs to `atomic-issues-prs`.

Everything remote is human-gated. Local work touches at most local commits, one feature branch, and a recovery ref during an approved history reshape. Remote work touches at most one push to `origin/<branch>`, the previewed uploads for that push, one PR/MR create or update, and any separately approved state transition. Each remote operation needs its own exact preview and separate explicit approval: the push, each upload, the create or edit, and any state transition. Approval of one operation never approves another operation. Rollbacks are `git reset --hard <prior-HEAD>` on the feature branch committed here, restoring the recovery ref after a local history reshape, `git branch -D <created-branch>`, and `gh pr close` / `glab mr close` or a body-restoring edit. Never move, reset, or delete the default branch ref. Never force-push (`--force` or `--force-with-lease`) and never rewrite published history. Never push to a protected ref; when protection status cannot be verified, stop. Never invent a default branch, remote, or forge.

## 1. Inspect the repository, forge, and auth

Run each context probe as its own call: `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`, `git remote`, and `git ls-remote --symref origin HEAD 2>/dev/null || echo DEFAULT_BRANCH_UNRESOLVED`.

Derive the forge (GitHub or GitLab) from the verified request URL or remote URL; ambiguity stops the run, so never guess GitHub. GitHub open state is `OPEN` and GitLab open state is `opened`; GitLab IIDs are project-scoped rather than global node IDs, and GitHub status names do not apply to GitLab.

In `pull-request` or `description-update` mode:

- On GitHub, run `gh pr view --json url,title,state 2>/dev/null || echo NO_OPEN_PR` and `gh auth status >/dev/null 2>&1 || echo GH_NOT_AUTHENTICATED`. Before any `gh` write, run `gh api user --jq .login`; stop if the user named an account and the login differs, otherwise show the login in the preview.
- On GitLab, run `glab mr view 2>/dev/null || echo NO_OPEN_MR` and `glab auth status >/dev/null 2>&1 || echo GLAB_NOT_AUTHENTICATED`. `glab` emits full REST resources with `-F json`, so filter with `--jq`. Self-managed hosts need `--hostname` or `GITLAB_HOST` with per-host auth, and older instances may lack newer flags, so check installed `glab --help` before relying on a flag.

Do not treat a nonzero aggregate auth status exit as unauthenticated without reading which account failed and which account is active. Public repository visibility proves neither authentication nor write permission, and API authentication proves neither Git credential-helper behavior nor permission to push the target ref.

Resolve the default branch from `git ls-remote --symref origin HEAD` alone, because the local `origin/HEAD` cache can be stale. On failure, fall back to `gh repo view --json defaultBranchRef` on GitHub or `glab repo view -F json` reading `default_branch` on GitLab. When every resolver fails, stop with `DEFAULT_BRANCH_UNRESOLVED` and never guess. When no `origin` remote exists, skip remote-default and PR/MR target resolution; after any detached-HEAD decision, commit locally and end with a local-only report. In `description-only` or `description-update` with a pasted PR/MR ref, skip working-tree gating and resolve that ref directly.

Finish condition: forge, active account (when remote writes apply), branch state, and resolved default branch (or `local-only` / pasted ref) are recorded with no unresolved ambiguity.

## 2. Check for an existing pull request or merge request

Skip this step in local `review-prep` mode or on a detached HEAD until a branch exists. On a detached HEAD, the `description-only` and `description-update` rules below still apply to a pasted PR/MR ref.

Check the state of any known prior PR/MR for the current head by project and number, even in `no-pull-request` mode. In `description-only` or `description-update` mode with a pasted PR/MR ref, check that ref instead: it is the sole target, and a PR/MR for the current head does not govern it. Stop on unknown state.

In `description-only` mode, when the PR/MR to describe has merged, draft it from its forge record alone. Take its target repository, base branch, commit list, and diff from that record, and go straight to steps 7 and 8. The state of the local checkout, a clean tree included, does not end this route. Commit and upload nothing for evidence: name the local artifact or state what is missing. Print the draft and stop. Never apply it, because this skill writes a description only to an open PR/MR.

In `description-update` mode, use the pasted PR/MR ref as the sole target when one was supplied; otherwise use the PR/MR identified for the current head. If that target has merged, report which PR/MR merged, stop, and start no follow-up.

In `pull-request` and `no-pull-request` modes, if the prior PR/MR has merged, never push the old head. Instead:

1. Resolve the follow-up target as in step 3, but default to the target repository and base branch from the merged PR/MR's forge record. Fetch the resolved base.
2. Compare the work with the fetched base. Check for an existing follow-up. If a follow-up exists or nothing remains, report the match or empty diff and stop.
3. Unless the user requested a new follow-up, report what remains and stop. Otherwise, start a separate run on a fresh branch from that base with only the outstanding changes. Repeat verification and obtain explicit approval of the new preview before pushing.

In `no-pull-request` mode, skip the rest of this step.

- On GitHub, run `gh pr list --head <branch> --state open --json number,url,title,body,state,isDraft,headRefName,headRepositoryOwner`. On a fork checkout, target the base repository with `-R <base-owner>/<repo>` and pass the bare branch name; `--head <owner>:<branch>` silently returns `[]` and causes duplicate PRs.
- On GitLab, run `glab mr list --source-branch <branch> -F json` and enumerate all pages with `-P` / `--per-page` and `-p` / `--page` before concluding. On a GitLab fork, `glab mr list` has no head-repository flag. Run `glab mr list -R <target-group>/<target-project> --source-branch <branch> -F json` and match each returned MR's source project and branch to the current head before concluding. Never treat another fork's MR as this branch's.

Exit 0 with `[]` proves no open PR or MR exists. Any nonzero exit means unknown (missing CLI, unauthenticated, offline): stop until presence is known and never treat unknown as none. When candidates return, match head owner, head repository name, and head ref to the current head; stop and show candidates on an ambiguous multi-fork match. Read every page before concluding: `glab mr list` needs `-P` / `--per-page` with `-p` / `--page` enumerated to the last page, and `gh pr list` results must cover every returned page for the head query. A nonzero exit, a timeout, or an uncertain response means presence is unknown: read the exact target back before any retry, and never treat an unreadable answer as none.

When the open-PR/MR result is empty and a create would follow in `pull-request` mode, check for a renamed predecessor before treating the branch as new. Exhaustively list closed PRs or MRs on the resolved target host and repository by a pagination algorithm that follows every page or cursor until the forge reports no next page. On GitHub, page `repos/<owner>/<repo>/pulls?state=closed` with `gh api --paginate`, or follow each `Link` next header, and collect every page. On GitLab, enumerate `-p` pages with `-P`/`--per-page` until the last page in the API metadata. Never use a fixed `--limit`, a page count, or a short result alone as proof of exhaustion. A nonzero exit, timeout, missing or repeated continuation, error page, or truncated listing means predecessor state is unknown: stop until every page is read. Match a closed item as a renamed predecessor only when all of these hold. Target identity matches the resolved target: GitHub `base.repo.full_name` and host equal the resolved target repository and `base.ref` equals the resolved base; GitLab target project resolves to the same host and full path and `target_branch` equals the resolved base. Source identity matches the current source repository resolved from origin: GitHub `head.repo.full_name` equals that repository; GitLab `source_project_id` resolves through the project API to that same project. A null or deleted source repository is unresolved identity. The item head SHA equals the current HEAD SHA. Real rename evidence holds: the former head or source ref differs from the current branch name, and `git ls-remote <source-repository-url> refs/heads/<former-ref>` succeeds with empty output, so the former ref no longer exists on that source repository. SHA equality and base equality alone never prove identity, across forks or within one repository. Stop and report the candidates if more than one item matches, if source or target identity cannot be resolved, or if rename evidence is missing. A renamed predecessor means the old PR or MR is closed for good: never reopen it. A replacement may be created only inside the step 9 preview and approval, and its body must link the predecessor URL. With a complete listing and no matching predecessor, proceed without one. Absence of evidence never authorizes skipping the preview.

Finish condition: you hold either the exact matching open PR/MR record or an exit-0 empty result proving none exists.

## 3. Resolve the target repository and base branch

Skip this step in `no-pull-request` and local `review-prep` modes unless a remote base ref is needed.

The branch pushes to `origin`. `atomic-issues-prs` fork mode is the only path in these skills that pushes elsewhere, and only after its own approval. This skill never creates a fork. A base branch or target repository named by the user wins over any resolved default and appears in the preview.

- If an `upstream` remote exists, the target is `upstream`.
- Otherwise on GitHub, run `gh repo view <origin-slug> --json nameWithOwner,parent,defaultBranchRef,viewerPermission`; a non-null `parent` is the target candidate. `WRITE`, `MAINTAIN`, or `ADMIN` on the target means direct filing. Anything else means the fork path, which `atomic-issues-prs` owns.
- On GitLab, bind source project, target project, host, and base branch as separate values from verified remotes. File the MR with `-R <target-group>/<target-project>` and, on a fork, `-H <head-group>/<head-project>`. Without a local clone, pass every input as flags (`--push` and `--fill` require a local clone).

Ask the user only when no single target is clear: no `upstream` and two or more non-origin candidates, `parent` disagrees with `upstream`, or `origin` shares no merge-base with the target. A fork that is only behind its parent is not ambiguous. For an organization-owned `origin` where `gh --head` cannot file directly, push the branch, report the compare URL, and stop.

Finish condition: target forge host, target repository, source repository, and base branch are unambiguously bound.

## 4. Place the work on a feature branch

Skip this step in `description-only`, `description-update`, and local `review-prep` modes when operating on an existing named branch.

- Detached HEAD: create a feature branch automatically; publication was requested and the branch is a reversible local choice. That local choice grants no push or PR authority; step 9 still needs exact preview approval before any remote write.
- Default branch with no local work: stop with nothing to do.
- Default branch with work: fetch a fresh default tip with `git fetch --no-tags origin refs/heads/<default>:refs/remotes/origin/<default>`, then run `git checkout -b <branch> <base>`. On uncommitted-overwrite refusal, stop and report the dirty paths without stashing, resetting, or discarding them. On fetch failure, stop rather than branching from HEAD.
- Never carry foreign commits silently: when `git log origin/<default>..HEAD` is non-empty before creating the branch, ask whether to carry those commits or base cleanly on `origin/<default>`.
- Feature branch: continue.

Finish condition: HEAD sits on a named feature branch whose base is known and confirmed.

## 5. Commit and optionally reshape local history for review

Skip committing in `description-only`, `description-update`, and local `review-prep` modes.

When uncommitted work exists, author commits with `commit` (one logical concern per commit, named-file staging, message file, no AI attribution). Do not restate those rules here.

Record the branch tip (`git rev-parse HEAD`), merge base (`git merge-base <base> HEAD`), commit range (`<merge-base>..HEAD`), changed paths (`git diff --name-status <merge-base>..HEAD`), and final tree identifier (`git rev-parse HEAD^{tree}`). If any of those remain ambiguous or the base ref does not resolve locally, stop with `blocked` and name the unresolved input before any mutation.

Rewriting local commit history is optional and separately gated. If the existing commit sequence and a clear PR description already tell the story, make no history rewrite and continue (in local `review-prep` mode this returns `annotated`).

When the user asks to reshape commits for review, or when splitting, reordering, or squashing would materially clarify review:

1. Require a clean working tree first; if dirty files exist, stop with `blocked` and list the dirty paths before any mutation.
2. Design a commit sequence where each commit has one coherent purpose, dependency order holds, and each change carries the tests or evidence that belong to it.
3. Preview the exact source commit range, proposed commit sequence, local branch to rewrite, recovery ref to create (for example `refs/backup/<branch>-pre-reshape`), and the fact that commit hashes will change.
4. Wait for explicit human consent to that exact preview. Without consent, change no history and report `not-authorized` alongside the annotation draft.
5. With consent, create the recovery ref at the original tip and execute only the approved rewrite. Never widen the changed path set or alter the intended final file contents. If the rewrite stops partway, restore the original tip from the recovery ref and stop with `blocked`, naming the failed operation and recovery state; never present a partial sequence as complete.
6. Prove tree identity after the rewrite: compare `git rev-parse HEAD^{tree}` byte for byte with the pre-rewrite tree identifier and verify commit order and messages match the approved sequence. If they differ, restore the original tip from the recovery ref and stop with `tree-mismatch` and both tree identifiers. If they match, keep the recovery ref and record old tip, new tip, recovery ref, and identical tree identifier (`ready-local`). In local `review-prep` mode, proceed to step 8 to emit the review surface and stop without pushing.

Finish condition: local commits are complete, tree hash and commit range against the merge base are recorded, and any history reshape is either skipped or proven tree-identical.

## 6. Verify the tree and state the push set

Skip this step in `description-only`, `description-update`, and local `review-prep` modes.

Run fresh verification commands for the exact tree about to be pushed and confirm exit status 0 in this session, unless fresh verification output for that exact tree hash already exists in this session. A failing check stops the run before any push and reports the exact failure. Keep every required check before the push even if the user asks to publish first.

State the exact push set:

- New branch on `origin` (`git ls-remote --heads origin <branch>` is empty): list `git log --oneline origin/<default>..HEAD`, materializing the remote-tracking ref first when this run created the branch.
- Existing branch on `origin`: refresh the tracking tip with `git fetch --no-tags origin refs/heads/<branch>:refs/remotes/origin/<branch>` (stop without pushing on failure) and list `git log --oneline origin/<branch>..HEAD`.
- No `origin`: report local-only with the commit list and stop.
- Fetch failure with no fetched base: stop and never preview from HEAD alone.

Finish condition: fresh green verification exists for the current tree and the exact list of unpushed commits is known.

## 7. Choose review evidence

Pick review evidence from what the change actually alters, classified by observable behavior and structure rather than file extension:

| What changed | Required evidence | Section heading |
|---|---|---|
| Visible behavior over time (UI interaction, animation, streaming, multi-step CLI flow) | Short screen recording (`.mp4`, `.webm`, or `.gif` for a short terminal clip) | `## Demo` |
| Visible static state (layout, styling, rendered output, terminal output) | Screenshot or terminal capture (`.png`) | `## Screenshots` |
| Structure or flow (architecture, data flow, state machine, request path, schema relations) | Diagram written in D2 and rendered to SVG; never a Mermaid block and never unrendered `.d2` source alone | `## Architecture` |
| No observable behavior or structural flow change (internal plumbing, type-only edits, pure refactor, inert docs) | Skip visual evidence without asking; include a concise validation note of what ran and its result | `## Validation` |

Rules that always apply to evidence:

- Load `references/review-evidence.md` whenever the PR or MR includes, generates, or uploads a recording, screenshot, terminal capture, or D2 diagram. Follow it for D2 render and validation commands, terminal and browser capture picks, GitHub and GitLab upload commands, size and format limits, SVG theme handling, and fallbacks. Skip loading it when no visual evidence applies.
- Never invent artifacts, and never label test output as `Demo` or `Screenshots`.
- When the user asked for visual evidence but supplied none and capture is not available in the environment, ask the user to capture or supply it; do not block opening the PR or MR on a missing visual, and state plainly what is missing and why.
- Never claim a file was uploaded when the CLI or API cannot upload it for the active forge, host, or permission level. When CLI upload is unsupported (for example a GitHub fork PR where the author has only `READ` permission on upstream, GitHub Enterprise Server, or an older `gh` without `--attach`), use the real fallback documented in `references/review-evidence.md`: commit rendered SVG files on the PR branch under an explicit path and link them by commit SHA, or insert a clearly marked placeholder asking the user to drag the video or screenshot into the browser PR box. Never commit video binaries to git history unless the repository already tracks them.
- If the fallback commits rendered SVG or source files, make that commit with `commit`, then return to step 5 for it and to step 6 for fresh verification and the push-set listing. The step 9 preview must list those files.

Finish condition: every needed evidence artifact is captured or rendered and verified (or explicitly marked for user capture/drag-and-drop), and its storage destination is decided.

## 8. Map risk and compose the title and body

Read the full diff (`<merge-base>..HEAD`) and commit sequence against the resolved base. Assess these six risk areas and tie every finding to exact changed paths and real observed evidence:

| Risk area | What to examine |
|---|---|
| Behavior | What changes for callers or users |
| Data and migration | Stored data, schema, or migration impact |
| Trust boundary | Authentication, authorization, input parsing, or permission crossings |
| Concurrency and lifecycle | Ordering, races, startup, shutdown, and cleanup |
| Compatibility | Breaks for callers, wire formats, configs, or supported versions |
| Tests and evidence | Which tests, runs, or artifacts cover each risk above |

Mark any claim with no supporting evidence as unverified. A passing test command alone never proves a review is complete.

Compose the title and body against the resolved base:

- Title: concise statement of the outcome.
- Purpose: one short paragraph stating what changes and why.
- Risk map: put the riskiest areas first, mapping each active risk to its paths and real evidence (and naming any unverified claim).
- Reviewer path: short ordered walkthrough across commits or key files so a reviewer reads the change in dependency order.
- Evidence: the section chosen in step 7 plus a concise validation note stating what was exercised and its result (or why no run was possible). In every proposed PR/MR body, list supplemental checks scheduled after publication as `not run`.
- Trailers: preserve any existing `Related:` or `Fixes` trailer on rewrites.

In `description-only` mode (or local `review-prep`), print the drafted title, body, reviewer path, and risk table here and stop with no remote mutation unless the user asks to apply it. Return `annotated` if history was not rewritten or `ready-local` if step 5 completed an approved tree-identical rewrite.

Finish condition: the drafted title and body cover purpose, ordered risks with paths and evidence, reviewer walkthrough, chosen media or validation note, and preserved trailers, written to a temp body file for remote modes.

## 9. Preview, get approval, push, and write the PR or MR

Preview the exact remote mutations operation by operation and wait for a distinct explicit human approval for each operation: the push, each upload, the create or edit, and any state transition. Approval of one operation does not approve another. A request, a plan, or approval of the local commits is not consent to any remote operation. Show:

- Push target (`origin/<branch>`), its protection status (verified unprotected; protected or unknown stops the run), and exact commit list.
- Supplemental checks scheduled after publication, marked `not run`.
- Authenticated actor and host for the push destination (GitHub login from `gh api user --jq .login`; GitLab username from `glab auth status` on the verified host), target repository, destination ref `origin/<branch>`, and head SHA.
- Uploads, when any file will be uploaded: every file, its size, and its exact storage location (GitHub `user-attachments` via `gh --attach`, GitLab project uploads via `POST /projects/:id/uploads`, committed branch path and commit SHA, or local file awaiting user browser drag-and-drop).
- Create or edit, in `pull-request` and `description-update` modes: forge, host, target project, base branch, head branch, head SHA, the complete title, and the complete body verbatim exactly as it will be sent. Never show an excerpt or a summary in place of the body. Include the predecessor URL from step 2 when one was found.
- State transition, when requested: the exact transition such as draft to ready, ready to draft, or a label change, as its own operation.

A body shown before uploads is a draft payload when uploads will insert URLs or Markdown into it. After uploads, rebuild the body file from the actual upload results and show the complete refreshed body again before the create or edit. An earlier create or edit approval does not cover a changed body or changed file destinations.

Verify the push destination is unprotected before showing the preview, using the same checks `commit-push-current` runs: on GitHub `gh api repos/<owner>/<repo>/rules/branches/<branch>` for an existing remote branch and `gh api repos/<owner>/<repo>/rulesets` matched against `<branch>` ref-name include patterns for a new one; on GitLab `glab api projects/<url-encoded-project-path>/protected_branches` matched against the branch name and wildcard patterns. Read every page before concluding unprotected (`--paginate` for GitHub rulesets; enumerate every GitLab page for protected branches); truncated or unreadable paging is unverifiable protection and stops the run. Any applicable rule or protected-branch match, an `evaluate`-only result, an unobservable answer, or a forge other than GitHub or GitLab stops the run without pushing.

No `glab` command has a dry-run mode, and `gh pr create --dry-run` may still push git changes, so never use a dry-run flag. This preview is the dry run. On refusal, silence, a timeout, or an auto-selected answer for an operation, stop that operation and every operation that depends on it. Refusal of the push approval means nothing is pushed. Refusal after the push stops before the upload, create, edit, or transition it governs, and reports the partial state exactly as it stands. A timeout or auto-selection is never consent. The number placeholders that `atomic-issues-prs` fills are the only exception, and only in that skill.

After the distinct push approval, immediately before pushing, re-run the push-set listing and the step 2 presence check and, in `pull-request` mode only, the renamed-predecessor discovery over every page, and re-verify actor, host, target repository, destination ref state, head SHA, resolved base, and unprotected status against the preview; if anything changed, re-preview the push and wait for fresh push approval.

Execute the approved remote writes:

1. In `pull-request` and `no-pull-request` modes only: repeat step 2's prior PR/MR check immediately before pushing. Stop on unknown state. If the request has merged, follow step 2 instead of pushing. Otherwise, under the push approval only, push with `git push -u origin HEAD`; never force-push.
2. In `no-pull-request` mode, go straight to step 10.
3. Re-verify PR/MR presence with the step 2 read immediately before create: a matching open item takes the update path, exit-0 `[]` takes the create path, and nonzero blocks.
4. Uploads, only under the separate upload approval for the previewed file list and destinations: On GitLab, upload each file to the target project first with `glab api`, then write the returned Markdown into the body file. On GitHub, keep local paths in the body and pass `--attach` at create or edit. Before any GitHub `--attach`, run `gh repo view <target-slug> --json viewerPermission` and continue only when the value is `WRITE`, `MAINTAIN`, or `ADMIN` on github.com or a ghe.com tenant. Otherwise use the fallback in `references/review-evidence.md` and name it in the preview. Before GitLab uploads, a 403 or a blocked upload also triggers that fallback. If any upload fails, lands partially, uses a fallback destination, or changes a destination or the body from the preview, stop the create or edit sequence. Rebuild the body file from the actual results, show the complete refreshed body and every changed destination, and wait for a fresh distinct create or edit approval. For GitHub --attach, the attach list is part of the upload preview and approval. A failed or partial attach changes the payload, so re-preview the refreshed body and destinations before any retry that sends them. Write the body to a temp file and pass `--body-file "$BODY_FILE"` (`gh`) or `--description-file "$BODY_FILE"` (`glab`), never inline `--body` / `-m` or stdin. Escape `"`, backticks, `$`, and `\` in the title.
5. Create or update, only under the distinct create or edit approval for the complete body actually sent (the refreshed body when uploads changed it):
   - New same-repo GitHub PR: `gh pr create --base <base> --title "<TITLE>" --body-file "$BODY_FILE"` (plus any `--attach` flags).
   - New upstream GitHub PR: add `--repo <upstream-slug> --head <fork-owner>:<branch>`.
   - Existing GitHub PR: pushed commits are already on it; treat the description rewrite as a separate edit operation: after the push and any uploads, show the complete refreshed title and body and wait for its distinct edit approval. When declined, leave the description unchanged. Any change from the previewed body needs a new preview and fresh approval. Then run `gh pr edit --title "<TITLE>" --body-file "$BODY_FILE"` (add `--repo` for upstream and any `--attach` flags).
   - New same-project GitLab MR: `glab mr create --source-branch <branch> --target-branch <base> --title "<TITLE>" --description-file "$BODY_FILE" -y` (`--draft` for draft; `--push` only with a local clone).
   - New fork GitLab MR: add `-R <target-group>/<target-project> -H <head-group>/<head-project>`.
   - Existing GitLab MR: pushed commits are already on it; treat the description rewrite as a separate edit operation: after the push and any uploads, show the complete refreshed title and body and wait for its distinct edit approval. When declined, leave the description unchanged. Any change from the previewed body needs a new preview and fresh approval. Then run `glab mr update [<iid>|<branch>] --title "<TITLE>" --description-file "$BODY_FILE" -y` (add `-R` for a non-local target; `--draft` / `--ready` for draft transitions; `-l` / `-u` for labels).
   - State transition: run draft, ready, or label flags only under the distinct transition approval. On GitLab those flags ride the update command, so include them only when that approval was recorded. Without it, send the edit without them and leave the state unchanged.

Finish condition: the approved push, uploads, create or edit, and any approved transition have returned under their own approvals, with any partial-upload error captured for step 10.

## 10. Read back and confirm landing

- `no-pull-request`: confirm `git status --porcelain` is empty and `git rev-list --left-right --count origin/<branch>...HEAD` prints `0 0`.
- `pull-request` and `description-update`: read back the complete body and target identity (`gh pr view --json url,title,body,state,headRefOid` on GitHub, or `glab mr view <iid> -F json` on GitLab). A URL or matching phrase alone is not verification. Confirm open state (`OPEN` on GitHub, `opened` on GitLab), previewed title, matching head SHA, and every expected media URL or placeholder in the body. When the body is empty or mismatched, treat re-applying as a separate edit operation: preview the complete body file, with every changed destination if any, and wait for a distinct explicit edit approval before re-applying from the same `"$BODY_FILE"`, then confirm with a fresh read. Never re-apply silently.

Approvals, unresolved discussions, draft state, project merge policies, and pipeline-to-head-SHA matching are separate gates this skill does not claim to prove. When GitLab MR pipeline state keyed by head SHA is needed, run `python3 scripts/inspect_mr_checks.py --host <host> --project <GROUP/PROJECT> --mr <IID> --json`.

Finish condition: read-back proves the remote branch and PR/MR state match the approved preview.

## When it goes wrong

- `gh` or `glab` missing or unauthenticated in PR/MR modes: stop before any commit and instruct installing or running `gh auth login` / `glab auth login --hostname <host>`.
- Clean tree with nothing to push: report nothing to do and make no mutation.
- Preview declined, ambiguous target unanswered, or commit list changed after approval: stop before the operation that was declined or changed. Decline before the push approval means nothing is pushed. Decline of an upload, create, edit, or transition after earlier operations landed stops that operation and reports the landed push and uploads exactly as they stand. Never report nothing pushed once a push has landed.
- Local history reshape failures: dirty worktree or unresolved base stops with `blocked`; declined preview returns `not-authorized` with annotation draft; mid-rewrite failure or differing post-rewrite tree hash restores the recovery ref and reports `blocked` or `tree-mismatch` with both tree hashes.
- Fetch, tracking-refresh, or base-resolution failure: stop before pushing and never fall back to an unanchored listing.
- No `origin`: report local-only with the commit list and never add or guess a remote.
- Diverged push rejection: report ahead/behind counts and never force-push.
- PR/MR create failure after push: report the exact `gh` or `glab` error; leave the pushed branch for retry.
- Partial attachment upload failure (`gh --attach`): uploads stop at the first failure, while earlier uploaded files are still written to the PR and `gh` exits non-zero while printing the PR URL. Read back the PR body to see which attachments landed. Retry only the remaining files, and only under a separate upload approval that previews those files and their destinations. Show the complete refreshed body and wait for a distinct edit approval before sending any retry. Note that removing a link from the body does not delete an uploaded `user-attachments` file.
- Empty or mismatched body after create or update: treat re-applying as a separate edit operation under step 10. Preview the complete body file, with every changed destination if any, wait for a distinct explicit edit approval, then re-apply from the same body file and confirm with a fresh read. Never re-apply silently and never leave a silent empty body.
- Transport failure: retain the exact approved body and target. Before retrying over an equivalent path, confirm the prior write did not already land and that the response is a transport or endpoint failure rather than a rate limit, abuse restriction, or permission denial; never switch transports to bypass restrictions. On an uncertain outcome, preserve the draft and report partial result without a compensating overwrite (`glab mr create --recover` is experimental persistence and does not replace read-back).
- Push failure: retain the sanitized exact remote error and classify authentication, authorization, protection policy, divergence, local resource denial, or unresolved transport evidence. Never display tokens, alter accounts or credential helpers, pool credentials, create a fork outside an approved `atomic-issues-prs` plan, or retry mutation to probe access. Never rewrite commits to evade secret or push protection; report the blocked push and the exact user-side action supported by the error. Identify local-path remotes explicitly instead of replacing them.

## What you hand back

- `pull-request`: pushed branch, commit hashes and subjects, PR/MR URL, created versus updated, media storage summary, and read-back verification.
- `no-pull-request`: pushed branch, commit hashes and subjects, and ahead/behind verification.
- `description-only` or local `review-prep` without rewrite: proposed title, body, ordered reviewer path, risk-to-path-and-evidence table, and status `annotated` with no remote mutation.
- Local `review-prep` with approved rewrite: original and rewritten tip hashes, recovery ref, identical pre- and post-rewrite tree hash, review surface, and status `ready-local` with no push.
- `description-update`: refreshed PR/MR URL and read-back verification.
- Local-only, declined, or failure paths: exact status (`local-only`, `blocked`, `not-authorized`, `tree-mismatch`, or exact remote error), recovery state, and commits left unpushed.
