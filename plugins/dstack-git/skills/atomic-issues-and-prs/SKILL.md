---
name: atomic-issues-and-prs
description: 'Use when the user says "atomic PRs" or requests splitting a body of work into atomic issues and pull requests or merge requests, with one concern per unit. Not for single-change pushes or uncommitted local-only commits.'
---

# Atomic issues and PRs

Split a body of work into atomic, independently reviewable and revertible units, publishing one PR/MR (and optional approved issue) per concern in dependency order.

## 1. Verify forge, auth, target, and rules

1. Derive GitHub or GitLab and exact host (including custom domain/port) from the verified URL or `git remote -v`; stop if ambiguous. Pin `--hostname` / `GH_HOST` / `GITLAB_HOST` on every CLI call.
2. Validate repository selector (`OWNER/REPO` or `GROUP/PROJECT`) and verify active login (`gh auth status` + `gh api user --jq .login`, or `glab auth status --hostname <host>`; never use `CI_JOB_TOKEN`).
3. Resolve canonical upstream target (`upstream` or `origin`'s `parent` / `forked_from_project`, else `origin`), default branch, and mode: `WRITE`/`MAINTAIN`/`ADMIN` (GitHub) or Developer+ (GitLab) on canonical target selects direct mode; otherwise fork mode.
4. Bind explicit `PUSH_URL` (`https://<host>/<canonical>` in direct mode, `https://<host>/<fork>` in fork mode) and verify its parent matches canonical target. If the fork does not exist, pause for explicit fork-creation approval before creating (`gh repo fork --clone=false` / `glab repo fork --clone=false`) and reading it back.
5. Read `CONTRIBUTING.md`, `.github/` or `.gitlab/` templates, and recent commit/branch conventions.

## 2. Cut, order, and verify atomic units

Each unit must have one reason to change, build and pass checks on its own committed tree, and leave the tree working if reverted:
- Cut by mechanism or contract (merge breaking signature cutovers with every in-scope caller migration and zero shims; keep behavior with its tests; isolate standalone rename/lint/format sweeps; re-check splits past 400 non-generated lines or 10 files, keeping indivisible mechanisms whole with reviewer file guidance).
- Base independent units on `<default>`. Stack only when unit B cannot build or pass without unit A (targeting `<parent-branch>` in direct mode; in fork mode, flatten onto `<default>` with a prerequisite warning at the top of the body).
- Snapshot the starting tree before extracting units, commit each unit cleanly on its intended base parent (named files, message file, no AI attribution), and pass typecheck, lint, and tests on each unit's own committed tree.

## 3. Route linkage and draft bodies

- Behavior-affecting units route to issue + PR/MR by default; mechanical units route to PR/MR only (honor user overrides such as PR-only or one shared tracking issue).
- New issue creation and any `Closes #N` line require separate explicit approval of the exact payload; reuse existing matching tickets without filing duplicates, and use `Part of #N` / `Refs #N` for shared tracking issues. If issue or `Closes` approval is withheld, publish the PR/MR without it and report the held item.
- Draft standalone issue and PR/MR bodies following repo templates with `#M`/`!M` and `#N` placeholders, verification results, dependency order, and visual/structural evidence where applicable.

## 4. Verify the publication plan

Load `references/routine-writes.md`. Before publishing, record and verify:
- Host, actor, canonical target, mode, `PUSH_URL`, and per-unit base/head full OIDs.
- Branch protection proof on the actual push project for every unit branch (`GitHub branch protection` in `references/routine-writes.md`, or full paginated GitLab `protected_branches` exact/wildcard match); block protected or unverifiable units.
- Exhaustive paginated duplicate and merged scan across open and closed PRs/MRs and issues on canonical target matching exact source project and head ref. Reuse exact-matching open prefix units read-only; route any unit verified `MERGED` through `After a merge` in `references/routine-writes.md` (`followup/pr-<M>-review` or `followup/mr-<iid>-review` for surviving work).
- Recorded media digests/tokens and separate explicit approvals for any new fork, new issue filing, `Closes #N` line, or old-ref removal / predecessor closure. On in-scope drift, discard stale payloads, rebind current OIDs, and reverify.

## 5. Publish units in dependency order

1. Create any approved shared tracking issue first and capture `#N`.
2. For each unpublished unit, verify single-parent match to `<base-ref>`, create `<branch>` at `<unit-commit>`, re-verify branch diff, checks, merged-race state, and push-project branch protection, then push `git push --no-follow-tags <push-url> <full-head-SHA>:refs/heads/<branch>` (fast-forward or new only; never force-push or push to default/protected refs).
3. Upload recorded ordinary PR evidence (verifying file bytes and SHA-256; omitting failed optional uploads without blocking the PR/MR).
4. Create or reuse the PR/MR on canonical target (`gh pr create --body-file` / `glab mr create --description-file -y`), stripping any unapproved `Closes` token.
5. File any approved per-unit issue (reusing exact matches), then substitute `Closes #<real-N>` in the PR/MR body only when approved.
6. Read back remote ref SHA, PR/MR URL, base/head OIDs, and rendered body. For requested direct-mode GitHub native stacks, link the verified ordered PR numbers and read back stack membership.

## Output

Report canonical target, mode, push destination, and per-unit branch, commit SHA, verification result, PR/MR URL (created or reused), issue URL (created, reused, or held), stack link status, and any blocked or held items.
