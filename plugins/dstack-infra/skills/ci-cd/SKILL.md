---
name: ci-cd
description: 'Use when setting up or modifying CI/CD pipelines, quality gates, test runners, or deployment pipeline configuration through workflow files, built minimal, fast, and inside a time budget by default. Not for triggering a deployment.'
---

# Author pipelines and deployment configuration that stay local

Author or update `.github/workflows/*.yml` or `.gitlab-ci.yml` and repo deployment configs locally with fixed blocking gate ordering, explicit timeouts, env-referenced secrets, deployment rollback steps, and local lint/schema validation. Perform zero remote mutations, secret uploads, or deployment triggers.

## 1. Bind provider, files, and budgets

Derive GitHub Actions vs GitLab CI (binding host and `GROUP/PROJECT`) from existing workflow files or verified remote URL; stop if ambiguous, unsupported, or missing ecosystem gate commands. Preview the exact file list before editing and touch only those files.

Apply strict defaults unless the user specifies tighter budgets: `10m` per-job timeout (`timeout-minutes` / `timeout`), `10m` total PR pipeline wall time, `1` gate workflow file (`+1` per deploy target), and `1` matrix entry per user-named target.

## 2. Fixed blocking gate order and speed rules

Run every applicable gate as blocking on PRs/MRs and `main` pushes (omitting inapplicable gates like bundle size on non-bundled libraries and noting why):
`lint -> typecheck -> unit tests -> build -> integration tests -> E2E (when included) -> security audit -> bundle size`

- Add GitHub `merge_group` or GitLab `merge_train` (`$CI_PIPELINE_SOURCE == 'merge_request_event' && $CI_MERGE_REQUEST_EVENT_TYPE == 'merge_train'`) triggers only when merge queues/trains are used, keeping synthetic `merge_group`/`merged_result`/`merge_train` verdicts distinct from MR head-SHA (`detached`) verdicts.
- Avoid duplicate PR + push runs; cancel superseded PR runs (never default-branch or deploy runs); install from lockfiles with lockfile-keyed caches; build once and pass artifacts downstream; split fast/slow test tiers; delete dead jobs/runners; never skip failing gates or rerun flakes as fixes.
- Reference secrets strictly via provider environment variables (if a secret is found in files, remove, rotate, and replace with an env reference). Require an explicit rollback stage/mechanism for every deployment stage.

## 3. Validate locally and route existing failures

- Validate workflow syntax locally (`actionlint` for GitHub Actions; `glab ci lint` for GitLab) plus project lint/build/test checks, verifying trigger filter boundary cases against the provider's documented grammar (`rules:if`, event filters) and resolving action/image tags to pinned commits/digests.
- When committed base/head candidates exist, rehearse integration locally in a disposable checkout via `git merge-tree` (never pushing temporary refs or bypassing mandatory queues/trains).
- Route any pre-existing CI run failure (`glab ci get --merge-request <iid>` / `python3 "<path-to-skill>/scripts/inspect_mr_checks.py" --host HOST --project GROUP/PROJECT --mr IID --json`, checking head SHA vs train pipeline SHA) back to the change owner with job name and error trace rather than rerunning.

## Output

Report written workflow/deploy config files, per-gate commands and inapplicable omissions, timeout/wall-time budget status, rollback mechanism (if deploying), and local validator results, confirming zero deployments triggered.
