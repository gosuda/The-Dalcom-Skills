---
name: pr-impact-quiz
description: 'Use when the user invokes this skill to generate targeted questions proving the author understands the change''s codebase effect, including one layer of an explicit GitHub stack. Not for reviewing the change: use reviews.'
disable-model-invocation: true
---

# PR impact quiz

Generate exactly three concrete, codebase-specific blast-radius questions in chat from author-supplied PR/MR material to test whether the author traced what the change touches. Strictly offline and read-only: make zero forge/network calls and zero file/VCS mutations (full review belongs to `reviews`).

## Offline input validation and three-axis question design

Require non-empty author-supplied PR/MR description, non-empty diff/summary, and codebase context (optional GitLab source/target/draft metadata, or pasted GitHub stack JSON matching `repos/OWNER/REPO/stacks/N` checked 2026-12-18 at https://docs.github.com/en/rest/pulls/stacks; halt with zero questions if description/diff is empty, stack URL is unpasted, or stack refs/SHAs disagree).

Map touched modules, boundaries, invariants, and callers (reviewing stack members strictly against their direct `base.sha..head.sha`, emitting one leading partial-coverage scope line only when some stack members were omitted), and emit 3 non-yes/no questions (1 total set of 3 even for stacks, attributing each question to its member PR + direct base) spanning three distinct axes:
1. Call-site behavior and in-scope caller migration completeness.
2. Boundary parsing and interior data/state invariants.
3. External contract compatibility (or GitLab target-branch / stack trunk compatibility).

Rewrite generic or yes/no drafts; return `non-converged` with zero questions if the supplied material cannot ground three qualifying questions.
