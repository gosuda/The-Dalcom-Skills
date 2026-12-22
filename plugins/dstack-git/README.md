# DStack Git

Git workflows for commits, branches, GitHub pull requests, GitLab merge requests, review feedback, and issues.

12 skills, category Coding. Install the whole plugin below, or take a single skill with `gh skill install`.

## Install

```bash
# Claude Code
/plugin marketplace add gosuda/The-Dalcom-Skills
/plugin install dstack-git@dstack

# Codex
codex plugin marketplace add gosuda/The-Dalcom-Skills
codex plugin add dstack-git@dstack

# omp
omp plugin marketplace add gosuda/The-Dalcom-Skills
omp plugin install dstack-git@dstack

# Devin
devin plugins install gosuda/The-Dalcom-Skills#plugins/dstack-git --yes

# Hermes Agent
hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-git --enable

# Antigravity
agy plugin install https://github.com/gosuda/The-Dalcom-Skills
agy plugin install dstack-git@dstack
```

### Individual (gh skill)

```shell
gh skill install gosuda/The-Dalcom-Skills plugins/dstack-git/skills/<skill> \
  --agent <agent> --scope user
```

`<agent>` is `claude-code`, `codex`, `cursor`, `grok`, `kimi-cli`, or `antigravity`.

Cursor, Grok, Kimi, Devin, Hermes Agent, and Antigravity install from this same tree. The repository README gives each command.

## Skills

Each row states when to reach for the skill. Invoke one as `/dstack-git:<name>` in Claude Code or Devin, `$<name>` in Codex, `/skill:<name>` in omp, `dstack-git:<name>` in Hermes Agent, or type `/` and pick it in Cursor.

| Skill | Trigger |
|---|---|
| atomic-issues-and-prs | Use when the user says "atomic PRs" or requests splitting a body of work into atomic issues and pull requests or merge requests, with one concern per unit. |
| automaintain | Maintain a repository backlog across issues, pull requests, and your own work. |
| commit-push-current-branch | Use when a human explicitly asks to commit and push to the checked-out branch (excluding the default branch) with no branch creation and no pull request. |
| gate-and-merge | Use when landing a queue of open PRs with native or synthetic merge queues, a GitHub PR Stack, or GitLab merge trains: gate each PR, sweep its review feedback to root cause, then merge, repair, hold, or close it. |
| git-branchless | Use when asked for multi-commit stack edits, rebases, fixups, or stacked-PR publishing with branchless git idioms. |
| git-cleanup | Use when the user explicitly invokes branch or worktree cleanup for a repo with accumulated local branches. |
| modernize | Use when a human explicitly asks whether an aging pull request should still land, whether an old PR should be rebased, or whether a stale branch should be revived. |
| post-merge-cleanup | Use when a landed merge, release, or completed change leaves loose ends to clean up. |
| propose-issue | Use when the user asks to propose an issue, file or open a bug report, or turn a reported defect into a tracked issue. |
| triage | Use when issues or external pull requests must move through a category and state machine with verification, grilling, and agent-ready briefs. |
| watch-and-repair-pr | Use when a human invokes a manual watch loop (drive or continuous), or autowatch or review-fix-loop delegates one watcher cycle, for one open PR or MR, including one member of a caller-frozen GitHub stack passed with a bound caller snapshot (original seed, stack id, trunk, frozen membership, and that member direct base and head pins): re-read the tape, prepare and verify local repairs for PR comments, failing PR CIs, and merge conflicts on its own branch, and report mergeable, blocked-with-owner, or handed-off; the authorized parent sends routine push, reply, and resolution writes under the initial request and reads each back. |
| worktree | Use when work needs an isolated git worktree: new work, an existing ref, a gated feature workspace, a manifest-tracked loop run, or a candidate patch captured without touching the current checkout. |

## Workflows

[docs/guides/choose-work.md](../../docs/guides/choose-work.md) shows how to choose between advice, planning, delivery, and maintenance, and how skills chain with the rest of the tree.
