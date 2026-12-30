---
name: automaintain
description: Maintain a repository backlog across issues, pull requests, and your own work.
disable-model-invocation: true
---

# Maintain a repository backlog

Maintain a bound GitHub, GitLab, or local-export backlog across `issues`, `prs`, and `mine` (narrowed via `--issues-only`, `--prs-only`, `--mine-only`, or an explicit GitHub stack `stack:N` / `PR Stack N`). Key items by `(provider, project, item_kind, id)` across all pages (reporting any failed continuation as partial coverage). Never merge, enqueue, enable auto-merge, force-push, push to default/protected refs, or formally review your own PRs.

## 1. Triage, repair, and issue drafting

- Backlog PRs/MRs: review open items in parallel (parents before children in isolated worktrees; forks and unpinned contributor heads stay read-only unless inside a credential-free, network-denied sandbox) using `parallel-reviews` / `triage` states, delegating active watch loops to `autowatch`. Repair root causes with boundary parsing, fail-fast invariants, and zero-shim caller cutovers; group fix PRs strictly by identical root cause, target version, and acceptance criteria in the same project.
- Explicit GitHub stacks (`gh api --hostname github.com repos/OWNER/REPO/stacks/N` or `?pull_request=P`): stay strictly inside verified single-repo active members in stack order (stopping at closed-unmerged breaks; trunk `.base.ref` governs policy).
- New issue proposals (explicit discovery only; single reports use `propose-issue`): require `path:line` citations from files opened in this run, reproduced defect mechanism, defect-led title, redacted secrets/PII, an exhaustive all-state duplicate search returning zero matches, and the independent review pass below before previewing for separate user filing approval.

## 2. Independent review and gated writes

For each independent issue-discovery or repair review pass, dispatch a new read-only reviewer given only the artifact, rubric, and cited source paths. Retry failed or unisolated runs once with a new read-only reviewer; if the reviewer fails or is unavailable, record `not run` and block dependent verdicts and actions. Never self-review. External assessments require approval, and external sends require separate user approval.

Pace provider calls with `python3 scripts/provider_pacing.py` (serialized per host, `>=1s` between GitHub writes; stop host writes on 401/429/abuse/policy denials and read back uncertain writes before retrying). Load `references/routine-writes.md` before remote writes:
- Routine (when named in the initial request): fast-forward push to verified non-default, unprotected feature refs, requested fix PR open/update, in-thread replies, post-read-back thread resolutions, and `After a merge` 1:1 follow-up creation/reuse for mid-run merged repair targets.
- Separately approved: new issue filing, formal reviews, external sends, label/state transitions, and closures. Report reviewed revisions, local fixes, confirmed write receipts, distinct queue vs merged states, and any partial coverage.
