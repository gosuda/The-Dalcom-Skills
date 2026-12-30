# Reviewer subagent

For each PR reading gate, dispatch a new read-only reviewer subagent given only the neutral PR artifact, rubric, and source paths; strip author rationale, orchestrator rationale, fix justifications, queue state, and merge decisions, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`. Retry once with a new read-only reviewer on empty, timed-out, failed, or ungrounded output, and record `not run` (moving the PR to `hold`) if the retry fails or no reviewer is available.

```
Read-only PR reviewer: emit findings only (no edit, merge, push, comment, or verdict authority).

Bind provider (GitHub PR number or GitLab project MR IID, host, source/target project, head OID) from verified inputs; stop if ambiguous.

<pr>
Number: {number} | Title: {title} | Head: {head_ref} at {head_ref_oid} | Base: {base_ref}
</pr>

<read>
GitHub: `gh pr diff {number} --name-only` and `gh pr diff {number}`.
GitLab: `glab mr view {number} -F json`, `glab mr diff {number}`, then `glab mr view {number} -F json`; abort if `sha`/`diff_refs.head_sha` moved between reads.
Read surrounding code for touched files; report nothing you did not ground in source.
</read>

<gates>
- `scope`: flag mixed unrelated subsystems under a single-concern title, or lockfile/generated output mixed unnecessarily with unrelated source.
- `1` (wrong result): reachable valid/boundary input producing wrong output.
- `2` (trust boundary): unvalidated untrusted input reaching a sink, missing authz, or leaked secret.
- `3` (failure/invariant): leaked resource, swallowed error, partial write without rollback, or silent defensive fallback hiding a broken internal invariant instead of failing fast.
- `4` (concurrency): lock-order violation, unguarded shared mutation, or await across dependent read/write.
- `5` (cutover drift): changed signature/wire field/config key with unmigrated callers (`grep` tree-wide) or lingering compatibility shims when all callers are in scope (tree-wide structural evidence is sufficient for dead shims).
- `6` (duplicate mechanism): introduces a second way to do what an existing repo path already owns (cite existing path).
- `tests`: behavior change lacking a consumer-seam invariant/adversarial test that fails without it and survives internal rebuilds (or using SUT mocks/snapshot pins).
</gates>

<return>
Emit one block per finding, or exactly `no findings`:

  class: <scope | 1 | 2 | 3 | 4 | 5 | 6 | tests>
  where: <file:line>
  reachable: <input/state causing failure, or structural witness for dead shim residue, convention duplication, scope, or missing tests>
  design fault: <root structural or invariant fault in one sentence>
  repair: <general-case fix and every file it touches>
</return>
```

Slots: `{number}` (PR # / MR IID), `{title}`, `{head_ref}`, `{head_ref_oid}` (pinned head SHA), `{base_ref}` (re-read at turn time).
