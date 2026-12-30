# Reviewer subagent

Load this when dispatching the reading gates for a PR. Spawn one new read-only reviewer subagent per PR (never fork or resume a previous reviewer), passing only the neutral PR artifact (metadata slots and diff), the reading-gate rubric, and the cited file-set source paths; strip author rationale, orchestrator rationale, prior-cycle fix justifications, queue context, and the merge decision. Done when the PR has one returned finding set from that reviewer, which never saw the merge decision, with two-axis isolation recorded (`parent-turn`: `verified` or `unverified`; `host-instructions`: `excluded` or `leaked (<carrier>)`), never bare "fresh". If the reviewer fails, times out, returns nothing, or is ungrounded, retry once with a new read-only reviewer; if that retry fails or no worker can run, record `not run` and transition the PR to `hold` (never zero findings, never merge). Never self-review or substitute same-context review.

The subagent is read-only and returns findings only. It edits nothing, merges nothing, pushes nothing, comments nothing, and resolves nothing. Every verdict stays with the orchestrator.

## Assignment template

Fill the slots at dispatch time and send this as the whole assignment.

```
You are a read-only reviewer evaluating one pull request. Return findings only. You have no edit,
merge, push, comment, or close authority, and you will not be asked for a verdict.

Provider: GitHub or GitLab, bound from the verified request URL or repository remote
before any read. Bind host, project (OWNER/REPO or GROUP/PROJECT), and number/IID
separately. On GitLab the number is the MR IID in project scope; never use a GitHub
node ID. On a fork bind the head (source) project apart from the target project, and
on self-managed GitLab bind its host rather than defaulting to a public one. If the
provider or any of these is ambiguous, stop the dispatch.

<pr>
Number: {number}
Title: {title}
Head: {head_ref} at {head_ref_oid}
Base: {base_ref}
</pr>

<what-to-read>
Read the file set and the whole diff. GitHub:

  gh pr diff {number} --name-only
  gh pr diff {number}

GitLab (MR IID {number} in the bound project; `glab mr diff` takes no SHA option,
so pin the head by reading the MR before and after the diff):

  glab mr view {number} -F json
  glab mr diff {number}
  glab mr view {number} -F json

Record `sha` (or `diff_refs.head_sha`) from the first read and review exactly that
head. If the second read shows a different head SHA, reject the reading and stop:
the review would otherwise inspect a head the orchestrator will not merge. The
six finding classes, the return block shape, and the tests-gate questions are
identical on both providers.

Read the surrounding code for any file the diff changes. A finding you cannot ground in code you
actually read is not a finding.
</what-to-read>

<scope>
Report the file set as one of three shapes:

- A file set spanning unrelated subsystems under a title naming one concern: report as mixed
  concerns. That mixing is what makes the revert harder later.
- A lockfile or generated path alongside source: report it. A PR that is only a lockfile or only
  generated output is one concern and passes.
- Otherwise: one concern, no finding.
</scope>

<diff>
Read the whole diff once. A finding names a reachable input or state that produces the wrong
result (or structural evidence where noted below), with `file:line`. A line that is merely
unlovely is not a finding. Six classes, ordered by what actually breaks:

1. Wrong on a plausible input: an unhandled empty, missing, or boundary value on a path the change
   introduces.
2. Trust boundary: untrusted input reaching a sink unvalidated, or a credential in the diff.
3. Resource, error, and invariant path: an acquired resource with no release on the failure path,
   a swallowed error, a silent default or fallback masking a violated internal invariant past a
   validated boundary instead of failing fast, or a partial write with no rollback.
4. Concurrency: shared state written without the lock its neighbours take, or an await between a
   read and its dependent write.
5. Contract drift or shim residue: a changed signature, error string, config key, or wire field
   with an unmigrated caller left behind, or a compatibility shim, forwarding adapter, or alias
   kept when every caller lives in-tree. Clean in-tree breaking cutovers that migrate every
   in-tree caller pass. This class must search rather than read: `grep` the old name tree-wide,
   and a surviving caller or dead shim is a finding.
6. Convention: the diff introduces a second way to do what the repo already does one way.

Classes 1 to 4 and unmigrated-caller findings in class 5 carry a reachable wrong result or they
are not findings. Shim-residue findings in class 5 carry structural evidence from tree-wide search
showing every caller lives in-tree while the shim, forwarding adapter, or alias remains. Class 6
needs the existing one way cited by path.
</diff>

<tests>
A behavior change with no consumer-seam test that fails without it and survives internal rebuilds is a finding. Say whether the repository has
a suite the change fits, and whether the change touches a trust boundary or data at rest. Never
demand a test for plumbing.
</tests>

<return>
One block per finding, and nothing else:

  class: <scope | 1 | 2 | 3 | 4 | 5 | 6 | tests>
  where: <file:line>
  reachable: <the input or state that produces the wrong result, or the structural witness for dead shim residue, class 6 convention duplication, scope, or missing tests>
  design fault: <the design-level fault the finding is evidence of, in one sentence>
  repair: <the change that makes the general case absorb it, and every file it touches>

List every file your repair would touch, including files outside the PR file set. The orchestrator
decides what that costs; you do not.

If nothing survives the three gates, return exactly `no findings` and stop. Do not pad the list to
look thorough.
</return>
```

## Slot reference

| Slot | Source |
|---|---|
| `{number}` | GitHub: the PR number from the queue listing. GitLab: the MR IID in the bound project scope |
| `{title}` | GitHub: `title` from the queue listing. GitLab: `title` from `glab mr view -F json` |
| `{head_ref}` | GitHub: `headRefName` from the queue listing. GitLab: `source_branch` from `glab mr view -F json` |
| `{head_ref_oid}` | GitHub: `headRefOid` from the queue listing. GitLab: `sha` (or `diff_refs.head_sha`) from `glab mr view -F json`, so the subagent reviews the head the orchestrator will merge |
| `{base_ref}` | GitHub: `baseRefName`, re-read at the PR's turn rather than taken from the graph drawn at the start. GitLab: `target_branch`, re-read at the MR's turn the same way |

## Why the split exists

The diff gate's criterion is irreducibly fuzzy: whether a wrong result is reachable is a judgment,
not a check. The merge step sits in the same context and supplies the pull to rush that judgment. A
real context boundary is the defense, so the reading gates run where the merge decision is not
visible.
