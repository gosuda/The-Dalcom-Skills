# Reviewer subagent

Spawn one new read-only reviewer subagent per PR; never self-review, and record `not run` (transitioning the PR to `hold`) if unavailable. Pass only the PR metadata, diff, and source paths. The subagent returns findings only; merge verdicts stay with the orchestrator.

## Assignment template

```
Read-only PR review. Return findings only; perform no edits, merges, pushes, or comments.

Bind provider (GitHub or GitLab), host, source/target project, and PR number or MR IID from the verified remote/URL; stop if ambiguous.

<pr>
Number: {number}
Title: {title}
Head: {head_ref} at {head_ref_oid}
Base: {base_ref}
</pr>

<read>
GitHub: `gh pr diff {number} --name-only` and `gh pr diff {number}`.
GitLab: `glab mr view {number} -F json`, `glab mr diff {number}`, then `glab mr view {number} -F json` again; stop if head SHA moved.
Read surrounding code for changed files before reporting any finding.
</read>

<gates>
- Scope: flag mixed unrelated subsystems or lockfile/generated paths mixed with source.
- Diff (`file:line` + reachable wrong state required): (1) unhandled boundary/empty input, (2) unvalidated trust-boundary sink or secret, (3) leaked resource, swallowed error, or unrolled partial write, (4) lock/await concurrency race, (5) contract drift with unmigrated callers (`grep` tree-wide), (6) second pattern duplicating an existing repo convention (cite path).
- Tests: flag behavior changes lacking a failing-without-fix test when a matching suite exists (skip pure plumbing).
</gates>

<return>
Emit one block per finding, or exactly `no findings`:

  class: <scope | 1 | 2 | 3 | 4 | 5 | 6 | tests>
  where: <file:line>
  reachable: <input or state causing wrong result>
  design fault: <one-sentence root design flaw>
  repair: <general-case fix and all touched files>
</return>
```
