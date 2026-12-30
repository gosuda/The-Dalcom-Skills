---
name: design-gate-brainstorming
description: 'Use when creative work is requested with no approved design, or a raw idea or repository must be developed into an approved design document. Not for work with an approved design in context.'
---

# Design gate brainstorming

Gate unapproved feature, component, or contract work on an explicit approved design before any implementation starts (stand down immediately if an approved design is already in context). Local-only (`Idea` and `Architectural` write one local doc; `Bounded` stays in chat; `Spike` emits a recommendation with any code marked throwaway; delete written files to roll back; zero remote mutations).

## 1. Classify into one path

Ask the user to pick if ambiguous:
- `Idea` (raw idea/repo with no change to existing work): gather problem, audience, and hard constraints; compare candidate mechanisms and pick the strongest; draft problem, approach, scope, and open questions; scan and redact all secrets/credentials/PII before saving (recording unreadable repo/URL gaps with reduced confidence tier and marking incomplete sections explicitly without fabrication).
- `Spike` (exploratory/unknown design space): return a recommendation only; mark all sketch code throwaway and never commit it as durable work.
- `Bounded` (single component / small surface): emit an in-chat design covering goal, constraints, boundary invariants, atomic in-scope breaking cutovers, and open questions.
- `Architectural` (cross-module, contract change, or durable blast radius): write a project-local spec covering problem, constraints, boundary contracts/invariants, atomic in-scope cutover plan, alternatives, and risks.

## 2. Cold architectural review and human approval gate

For `Architectural` specs, run an independent review against acceptance criteria before handoff: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Revise on supported findings with a fresh reviewer each pass; halt and report blockers if `not run` or non-convergent.

Present the finished design/recommendation and record explicit human `approved`, `approved-with-changes`, or `rejected` (revising and re-asking on changes/rejection; zero implementation runs before `approved`).
