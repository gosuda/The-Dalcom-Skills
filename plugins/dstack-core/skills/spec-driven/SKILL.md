---
name: spec-driven
description: 'Use when starting a project or feature, requirements are unclear, or a change crosses modules. Accepts new specs and already-approved specs via the existing-spec entry.'
---

# Spec-driven development

Vague requirements become a reviewed spec, the spec becomes an approved plan and task list, and the tasks get built through tests that attack the acceptance criteria. Nothing gets implemented until a human has approved the spec behind it. All writes stay local to the working tree, with version control as the rollback. Remote mutation, credential exposure, and irreversible actions are outside this skill.

Call on this skill for a new project or feature, unclear requirements, a change crossing modules, reviewing a draft spec or plan, or work past roughly 30 minutes.

## Map capabilities before specifying

Every request needs its scope anchor first: the module, package, or directory boundary the work affects. The anchor bounds the spec, and work outside it belongs in a separate request. Single-capability requests go straight to a spec once anchored. Decomposition comes first only when one requirement bundles several independently testable capabilities: distinct capabilities with their own consumers or data, acceptance criteria that cluster into separately shippable groups, or one capability cuttable without rewriting the others.

For a bundled request, propose a small capability map: a module table with build order, stable kebab-case module ids chosen once, one-way dependency arrows with no cycles, and contracts living in the provider module spec. Save the approved map at the project root and name each module spec after its id. Module boundaries decided mid-implementation count as unapproved, so a multi-capability spec without an approved map stops here.

Already holding a draft spec or plan to review? Enter at `Run staged Goldfish review before approval` below. Already holding an approved spec? Skip the mapping, assumptions, and spec-drafting steps below and enter at planning (run staged Goldfish review on the resulting plan before approval). Map every requested behavior to at least one spec statement, list each unmapped request as a spec gap, and stop until the gap is approved as a spec addition. A spec may describe approved new behavior contradicting current implementation. That is a migration directive, not a conflict to surface and stop over. A previously pushed commit never exhausts authority for new reversible local edits.

## Surface assumptions, then write the spec

List every assumption under consideration and get each one corrected or confirmed. Ambiguous requirements never get silently filled.

The spec covers six areas:

- Objective: what gets built and why, who uses it, what success looks like.
- Commands: full executable build, test, lint, and dev commands with flags, for the stack the project actually uses.
- Project structure: where source, tests, and docs live.
- Code style: one real snippet in the project language showing naming and formatting rules.
- Testing strategy: the seams where the feature gets tested, preferring an existing seam, with framework, locations, coverage expectations, and which level covers each concern.
- Boundaries in three tiers: always do, ask first, never do.

Vague requirements get reframed as testable success criteria with confirmed targets. Where the project already uses an artifact format, keep it. This skill owns clarification, content, and approval gates rather than any external tool format.

## Run staged Goldfish review before approval

Before presenting a spec or plan for human approval (or when asked to review an unapproved spec or plan), run staged Goldfish review. Spawn a new read-only reviewer subagent per stage; never fork or resume an earlier reviewer. Pass only the artifact, the stage contract or rubric, and referenced source paths (for stage 2 comprehension, pass only the document so self-containment is tested); omit author rationale, claims, reasoning, deliberation, and narrative self-report. Report `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)` separately; never claim a bare `fresh`, and report carrier-injected `AGENTS.md` or `CLAUDE.md` as leaked when the harness cannot exclude it. Retry a failed, timed-out, or empty reviewer once with a new read-only reviewer; if it still fails or subagent spawning is unavailable, record `not run`, block the dependent verdict, never zero findings and never self-review.

1. Zoom-out: evaluate simplicity, YAGNI, and existing-code reuse verified via code search; reject speculative abstractions, premature optimization, and low-level weeds in high-level specs.
2. Paraphrase-first comprehension: the reviewer paraphrases each section independently before listing findings; an unparaphrasable section is a blocker, and a wrong paraphrase is a finding.
3. Design critic: stress-test edge cases, hidden coupling, missing failure modes, and unstated assumptions against considered alternatives. Compare each new or amended clause under review with all other clauses on the same subject. If changes are unmarked, compare all clauses on each subject under review. Flag contradictions for resolution before approval.
4. Re-zoom-out on review additions: re-check everything added while resolving stages 1 through 3 so review fixes do not bloat the design.
5. Implementation readiness: verify referenced paths, symbols, signatures, and test seams against real code so no design choice stays open for the implementer; once approved, the plan's file list becomes the write boundary for implementation.

Run stages 1 through 4 on specs (plus stage 5 when the document includes an implementation plan). For a standalone plan, run stage 5, and run stages 1 through 4 on any new design choices not already covered by an approved spec. Resolve valid findings or carry unresolved trade-offs forward before seeking approval.

## Get approval at each gate, in order

After running stages 1 through 4 (or recording `not run`), present the spec, review isolation and status, and open trade-offs to the human and wait. Once it is saved, summarize it, list open questions, and stop the turn. Planning and code never start in the same turn. The human resolves every trade-off and grants approval.

From the validated spec, plan components and dependencies, implementation order, exact target file list, risks with mitigations, parallel versus sequential work, and verification checkpoints between phases. Every implementation step gets validated against the codebase before seeking plan approval: each referenced path, type, and interface exists or is created by an earlier step, and each unconfirmable reference lands in Open questions with the check that would settle it.

After running staged Goldfish review on the plan (stage 5, plus stages 1 through 4 for unreviewed design choices, or recording `not run`), present the plan, review isolation and status, and any open trade-offs, and wait for human approval. Break the approved plan into discrete tasks, each finishing in one focused session with explicit acceptance criteria, a verification step (test, build, or manual check), dependency ordering, and no more than about five files touched. Present the task list and wait for approval.

Withholding approval ends forward motion. Surface the specific objection and wait. A scope widening or a late-breaking assumption sends the work back to the spec: update it, get approval, then proceed.

## Build through attacks, keep the spec alive

Keep implementation writes inside the approved plan's file list. Each task turns its acceptance criteria into attacks that must fail red for the right reason. Implementation continues until the attacks stop breaking the code. Tests and fixtures never get bent to reach green. Load only the spec sections and source files the current task needs.

Decisions or scope changes update the spec first, then the code. Commit the spec alongside the code and reference the spec section each change implements. Without a written, saved, approved spec, the work is not done and implementation should never have started. Where the human never approves, the skill ends with no implementation, stated explicitly.
