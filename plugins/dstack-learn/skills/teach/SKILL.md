---
name: teach
description: 'Use when the user wants a course, a learning workspace, or ongoing teaching across sessions, with cited lessons and retention-gated advancement. Not for one-off explanations: use explain-concept.'
disable-model-invocation: true
---

# Teach

Run a persistent, version-controlled course workspace in the working directory (`MISSION.md`, `RESOURCES.md`, `./lessons/`, `./reference/`, `./assets/`, `NOTES.md`, and lazy `./learning-records/`). Mutate zero remote state. Route one-off answers to `explain-concept` and standalone explainers to `explainer-artifact`.

## 1. Guard workspace invariants

- Vague goal ("get fitter"): keep interviewing until a concrete, verifiable outcome exists before writing `MISSION.md`.
- Corrupt workspace files (`MISSION.md`, `RESOURCES.md`, `GLOSSARY.md`, lessons, records): quarantine as `<filename>.corrupt-<timestamp>` and stop `blocked`; never reconstruct user state from chat memory or overwrite existing user work.
- Existing valid workspace: read `MISSION.md`, `./learning-records/`, `GLOSSARY.md`, and `NOTES.md`, then resume.
- Zero parametric fabrication: every lesson requires a high-trust cited source; record missing coverage under `## Gaps` in `RESOURCES.md` and ask the user before using lower-trust material.
- Failed retention twice on one topic: audit all `./learning-records/` for prerequisite gaps and stop `blocked`.

## 2. Initialize or update course files

Load format specs before writing:
- `references/MISSION-FORMAT.md` for `MISSION.md` (single concrete screen-length mission).
- `references/RESOURCES-FORMAT.md` for `RESOURCES.md` (high-trust sources annotated under Knowledge / Wisdom, aggressively pruned).
- Write shared `./assets/style.css` once for clean screen and print typography.

## 3. Deliver one sourced lesson at a time

Verify retention of the prior lesson (question, exercise, or demonstrated experience) before advancing. Pitch `./lessons/0001-<dash-case-name>.html` (incrementing sequence) to the learner's zone of proximal development:
- Order prerequisites before dependents; surface genuine cycles in a learning record and teach their shared core first.
- Minimize extraneous load during acquisition; apply retrieval, spacing, and interleaving during practice; balance quiz option lengths without formatting tells.
- Give each promised usage mode its own verified primary runnable example (running folded setup); label every block (`runnable source`, `command`, `illustrative output`, `pseudocode`) with producer and version, keeping unrunnable blocks `blocked`.
- Open finished HTML lessons via CLI when available.

## 4. Maintain glossary, records, and references

- `GLOSSARY.md` (`references/GLOSSARY-FORMAT.md`): add a term only after the learner uses it accurately; pick one canonical term and list aliases to avoid.
- `./learning-records/<insight-slug>.md` (`references/LEARNING-RECORD-FORMAT.md`): record only demonstrated non-trivial insight, disclosed prior skill, corrected misconceptions, or confirmed mission shifts. Preserve stored records and legacy IDs untouched; supersede contradicted records via `Status: superseded by [New Insight Title](target.md)` instead of deleting.
- Distill `./reference/*.html` cheat sheets and store steering preferences in `NOTES.md`.
