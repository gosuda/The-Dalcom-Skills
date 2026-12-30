---
name: ci-cd
description: 'Use when setting up or modifying CI/CD pipelines, quality gates, test runners, or deployment pipeline configuration through workflow files, built minimal, fast, and inside a time budget by default. Not for triggering a deployment.'
---

# CI/CD

Author or update local repository CI workflow and deployment config files (`.github/workflows/*.yml` or `.gitlab-ci.yml` + requested local deploy configs) with fixed-order blocking gates, env-referenced secrets, explicit deploy rollbacks, and local linter/check validation (VCS rollback; zero remote pushes, secret-store writes, branch-protection edits, or live deployments).

## 1. Provider binding, fixed gate order, and `10m` time budgets

Preview the exact local file write set upfront. Detect GitHub vs GitLab from existing CI files or verified remote URL (halting on ambiguity or unsupported providers; binding GitLab host, `GROUP/PROJECT`, and fork source/target projects separately; asking for missing ecosystem commands rather than guessing).

Enforce the blocking sequence on every PR/MR and `main` push (omitting non-applicable gates like library bundle size with explicit rationale; deleting dead jobs/runner refs on edits):
`lint -> typecheck -> unit tests -> build -> integration tests -> [optional blocking E2E] -> security audit -> bundle size`
(e.g., `pnpm exec biome check .` / `tsc --noEmit` / `vitest run` / `build`; `uv run ruff check` / `ruff format --check` / `pyright` / `pytest` / `uvx pip-audit`; `forge clippy` / `test` / `build` / `audit`; GitLab `stages:` + parallel `needs:` + `rules: - if: $CI_PIPELINE_SOURCE == 'merge_request_event'`, https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/).
- Bind candidate types cleanly (checked 2026-12-18): head PR/MR pipelines must match exact head SHA (GitLab `detached` counts as head only on SHA match); add GitHub `merge_group` (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) or GitLab `merge_train` (`$CI_MERGE_REQUEST_EVENT_TYPE == 'merge_train'`, https://docs.gitlab.com/ci/pipelines/merge_trains/, https://docs.gitlab.com/ci/variables/predefined_variables/) triggers ONLY when queues/trains are used, keeping synthetic `merge_group`/`merged_result`/`merge_train` verdicts strictly separate from head verdicts.
- Enforce budgets (unless user overrides): `10m` explicit job timeout (`timeout-minutes` / `timeout`), `10m` PR wall time, `1` gate workflow + `1` per deploy target, `1` matrix row per named target, single-trigger deduplication, PR-only concurrency cancellation (never `main` or deploys), lockfile-keyed dependency/compiler caches, build-once artifact fan-out, shallow fetch, and fast/slow test sharding (never fixing slow/red gates by disabling rules, skipping applicable checks, or rerunning flakes).

## 2. Secret references, deploy rollback, local validation, and failure routing

- Reference secrets strictly via provider env vars (rotating and scrubbing any leaked literal immediately) and require an explicit rollback step on every requested deploy stage.
- Validate locally: run project checks, `actionlint` (GitHub) or `glab ci lint [--dry-run] [--include-jobs]` (GitLab, https://docs.gitlab.com/cli/ci/lint/), verify filter boundary cases against provider `rules:if` / event grammar (https://docs.gitlab.com/ci/jobs/job_rules/), resolve pinned action/image tags to commit/digest, and run disposable `git merge-tree` serial rehearsals for committed base/head pairs (https://git-scm.com/docs/git-merge-tree; never bypassing mandatory queues/trains).
- Route existing CI failures to the change owner with job name, logs, and SHA (`glab ci get --merge-request <iid> -F json` + `glab ci trace` or `python3 "<path-to-skill>/scripts/inspect_mr_checks.py" --host HOST --project GROUP/PROJECT --mr IID --json`, checking `GET projects/:id/merge_trains/merge_requests/:iid` separately for train pipelines, https://docs.gitlab.com/api/merge_trains/). Return written files, validation status, budget assessment, and non-applicable gate notes.
