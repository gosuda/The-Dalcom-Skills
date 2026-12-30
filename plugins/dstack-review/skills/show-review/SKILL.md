---
name: show-review
description: 'Use when the user wants a per-finding visual walk through a diff, PR, MR, or one layer of an explicit GitHub stack (stacked PRs / PR Stack). Not for written review reports: use reviews. Not for codebase tours: use show-me.'
---

# Show review

Walk a diff interactively in chat one reachable finding per turn (ranked ship-blockers -> degraded edge paths -> nits, never pre-listing unseen findings), pairing each defect with one minimal visual and a `Keep / Skip / Discuss` choice. Read-only: write zero files, post zero forge comments (`reviews` / forge tools own those), and patch nothing (`show-me` tours non-diff code).

## Target/stack binding, turn loop, and close

1. Bind diff from named files, working tree, branch..base, `gh pr diff`, or host/project-verified `glab mr diff <iid>` (halting on forge ambiguity; reporting `0 findings.` immediately on empty/binary/lockfile/generated-only diffs).
2. On explicit stack requests (`stack:<N>`, `PR Stack <N>`, or single-match paged `repos/OWNER/REPO/stacks?pull_request=<P>` -> `stacks/<N>`; checked 2026-12-18 at https://docs.github.com/en/rest/pulls/stacks), walk whole stacks bottom-up or a single selected layer against its direct `base.sha..head.sha` (never cumulative trunk diff), labeling every turn with `(stack N, PR, direct base ref/SHA, head ref/SHA)` and re-reading live tuples before every turn and close (invalidating and re-deriving a member's decisions if its tuple moved).
3. Emit each turn as: (a) minimal visual (`focused diff`, `pseudocode`, `call tree`, `component tree`, `shallow file tree`, `diagram`, or `whole block`), (b) 1-2 lines naming defect, reachable impact, and `file:line`, and (c) single-select `Keep / Skip / Discuss` (`(Recommended)` on `Keep` for reachable bugs, `Skip` for non-behavioral nits; `Discuss` gets 1 round before `Keep / Skip`). After 8 behavioral turns, offer `skip the rest (Recommended)` vs `continue` (honoring `"skip/keep the rest"` anytime).
4. Close with one tally line (`kept`, `skipped`, `discussed`, plus any uncovered stack members) and, if `kept > 0`, one single-select (`Stop (Recommended)`, `apply the kept findings`, or `grill the kept findings until clean`).
