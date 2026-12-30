# Bind a native GitHub PR Stack

Load only for explicit GitHub stack requests (`PR Stack N`, `stack:N`, `https://github.com/OWNER/REPO/stack/N`, or the stack containing PR `P`) on a verified `OWNER/REPO`. Stack `N` is not PR `N`; lone PR/MR/comment URLs never expand, and selectors alone grant zero writes.

## Verify ordered members and select eligible work

1. For containing-PR `P`, paginate `gh api --hostname github.com --paginate 'repos/OWNER/REPO/stacks?pull_request=P'` and require one match (`N`). Read `gh api --hostname github.com repos/OWNER/REPO/stacks/N` ([GitHub REST stacks](https://docs.github.com/en/rest/pulls/stacks), checked 2026-12-18), requiring `.number == N`, trunk `.base.ref`, `P` occurring once (if `P`-scoped), and same-repo ordered `.pull_requests[]` (`number`, `state`, `draft`, `merged_at`, `base.ref`/`sha`, `head.ref`/`sha`, `repo.id`).
2. Validate direct-base links before filtering: member 1 `base.ref == trunk`; child after open parent `base == parent head`; child after closed/merged parent `base == parent confirmed base` (observe retargets only). Any partial page, mismatch, or broken link stops the stack without repo-wide fallback.
3. Membership bounds census only: closed-unmerged parents block all descendants; preserve draft status; pin full head SHAs and sandbox untrusted code; schedule eligible open members parent-first and re-verify stack + heads before any preview or write (re-binding on drift). Reject `parallel:merged` with stack selectors; if an assigned open repair target merges mid-run, stop stack writes for it and run `After a merge` (`routine-writes.md`) as an ordinary 1:1 follow-up outside the stack.
