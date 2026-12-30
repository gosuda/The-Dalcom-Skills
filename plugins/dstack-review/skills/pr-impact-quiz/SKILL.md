---
name: pr-impact-quiz
description: 'Use when the user invokes this skill to generate targeted questions proving the author understands the change''s codebase effect, including one layer of an explicit GitHub stack. Not for reviewing the change: use reviews.'
disable-model-invocation: true
---

# Quizzing what a change really touches

Autonomy: Within the requested scope and this skill's authority, decide routine details from evidence, act and verify without asking permission. Ask only when a material decision cannot be inferred or a required checkpoint applies. Respect read-only limits and explicit stops.

This skill does not review the change (that belongs to reviews). It tests whether the author understands what the change does to the existing codebase, by writing three questions only the person who traced the blast radius could answer well. Everything here is read-only: no file, VCS, credential, paid, published, deployed, or remote mutation, and the questions return in chat only.

## What you work from

All material is author-supplied. You never call out to any forge, because provider ambiguity never justifies a remote read.

- PR or MR description (required): the authored description of the change, including motivation, scope, and expected behavior.
- Diff or change summary (required): the diff itself or a structured summary of what changed.
- Codebase context (required): language, primary modules, and key patterns in the affected area.
- MR context (GitLab only, optional): source and target branch names plus draft state. When present, one question must probe target-branch compatibility. For fork MRs, bind source and target projects separately.
- Stack binding (only when a GitHub stack is named): author-supplied stack detail for the questioned member(s): stack number, trunk ref, PR number, direct base ref/full SHA, head ref/full SHA, state, and draft. A stack URL by itself is not diff material and does not override the no-forge-call rule; paste the detail instead (shape checked 2026-12-18 against https://docs.github.com/en/rest/pulls/stacks : `.number`, `.base.ref` for trunk, ordered `.pull_requests[]` with base/head refs, full SHAs, and repo IDs, as in a `gh api --hostname github.com repos/OWNER/REPO/stacks/N` read the author ran). All supplied members must belong to that one repo, and Stack <N> is not PR <N>.

When the description or diff is absent or empty, state what is required and generate nothing. When the diff contains no changed lines, state that no changes are present and generate nothing. No partial output counts: when the completion bar below is not met, no questions go out.

## How the three questions earn their place

Read the description and the diff, then map what the change touches: the primary modules, interfaces, and data flows, and the possible effects on callers, downstream consumers, and shared state. From that map write exactly three impact questions with these properties:

When a stack is named, the count stays three in total, never three per member. Each question names its member PR and direct base, and the diff behind it is that member's layer against its direct base, not the cumulative diff against trunk; trunk appears only as compatibility context, as the target-branch probe does for GitLab MRs. If the supplied detail and the supplied diff disagree on PR number, refs, or full SHAs, or the supplied material has been superseded, generate nothing and state the refreshed material required. If the supplied members cover only part of the stack, probe only the supplied layers and say which members were not supplied.

- Each question targets a specific area of this codebase, not a generic concern.
- Each question demands a concrete answer. Anything answerable with yes, no, or "I checked" fails the bar and is rewritten or dropped.
- The three questions probe different impact axes: migrated call-site behavior and zero-shim cutover completeness, fail-fast data and state invariants, and persisted-data or external-consumer boundary impact (or the target-branch integration probe when GitLab MR context is present).

Rewrite draft questions that are generic, redundant, or yes-or-no answerable. If the supplied material cannot support three questions with the properties above, the completion bar does not hold: present none and report the run as non-converged.

## What you hand back

Three concrete, non-generic impact questions in chat, each aimed at a distinct area of effect on this codebase and, for a stack, attributed inside the question to its member PR and direct base. When a stack is named and coverage is partial, one scope line naming the members not supplied precedes the questions; that line is the only addition to the format. Nothing else is the deliverable: no review verdict, no fix list, no remote write.
