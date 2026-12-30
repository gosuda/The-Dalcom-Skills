---
name: github-solution-research
description: 'Use when a bug, integration failure, dependency issue, unclear API usage, implementation blocker, or tool-capability need calls for GitHub solutions. Not for source or remote-system changes.'
---

# GitHub solution research

Profile a local bug, blocker, or capability need from workspace files/logs first, search GitHub via `gh` for maintainer-confirmed issues, merged fixes, releases, examples, or candidate repos, rank by problem fit (`references/research-rubric.md`), and translate the strongest match into a minimal local adaptation plan (`references/extraction-playbook.md`). Strictly read-only chat output (never touch private repos without explicit authorization, and never pass/persist tokens, cookies, private code, or secrets into prompts, subagents, or logs).

## Local profiling, `gh`-first search, fit ranking, and adaptation

1. Extract goal, exact error/symptom, repro path, versions, runtime/framework, and local constraints before prompting. Vary search framings across component, failure, trigger, and workaround (reading actual closure reasons; requiring matched causal mechanism + active local call path rather than symptom overlap alone).
2. Fan out read-only research subagents only across `>=2` independent ecosystems or broad repo surveys (stating why when skipped; deduplicating overlapping hits and directly verifying top claims via `gh`/source/docs).
3. Query `gh search issues|prs|code|repos`, `gh issue|pr|repo view`, and `gh api` (checking `gh auth status` only on 403/429/auth errors; testing reusable public APIs/datasets with a minimal request before scraping). Rank by exact problem/version/mechanism fit and maintainer/merged/test proof first, using Stars/forks/activity/license only as maturity tie-breakers (including both repo URL and verified live demo URL—or downgrade—for UI/template candidates, and cross-checking security/auth/payment/infra hits against current official docs).
4. Load `references/extraction-playbook.md` to map what to reuse via public interfaces, what to adapt locally, license/attribution obligations, what to avoid copying, and the local verification command (labeling weak/offline results `first-principles` or `local-only` with explicit confidence).
