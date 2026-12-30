---
name: visual-diff-review
description: 'Use when asked to review a diff, one layer of an explicit GitHub stack (stacked PRs / PR Stack), as a 7-section visual page, a risk-first PR canvas or localhost HTML review, or a zoomable PR walkthrough map. Not for interactive CLI/chat review walks: use show-review.'
---

# Visual diff review

Render a branch, commit range, PR, stack, or working-tree diff into one local self-contained visual review artifact (delete/overwrite file to roll back; zero remote writes; use `show-review` for turn-by-turn walks):
- Default 7-section HTML (`diagrams/visual-diff-review.html`): follow procedure below.
- Risk-first `.canvas` (`<pr-identifier>.canvas`) or `/tmp/pr-review-<number>.html`: load `references/canvas-review.md`.
- Four-view D3 walkthrough (`./pr-walkthrough-site/index.html`): load `references/walkthrough-map.md`.

## Stack binding and seven-section HTML build

For explicit GitHub stack requests (`stack:<N>`, `PR Stack <N>`, or single-match paged `repos/OWNER/REPO/stacks?pull_request=<P>` -> `stacks/<N>`; checked 2026-12-18 at https://docs.github.com/en/rest/pulls/stacks), select only the requested layer or all verified members on whole-stack requests, evaluate each selected member strictly against its direct `base.sha..head.sha` inside one shared 7-section artifact (attributing every row/hunk/risk/log entry to `(stack N, PR, direct base ref/SHA, head ref/SHA)`), and refresh bindings before build and before open/report (rebuilding on SHA/state drift and marking unread selected members `INSUFFICIENT EVIDENCE`).

Resolve target against base (`main`/`master` or direct stack base; halt on unresolved ref or empty diff) and populate `diagrams/visual-diff-review.html` in exact order (marking unsupported sections `INSUFFICIENT EVIDENCE` without fabricating citations, and rolling back partial writes on I/O error): `1. Overview` (files/components), `2. Before State`, `3. After State`, `4. Risk Assessment` (correctness, performance, security, compatibility), `5. Coupling Analysis`, `6. Merge Recommendation` (`merge`, `defer`, or `reject`), and `7. Evidence Log` + rollback note.
