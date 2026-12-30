---
name: cross-critique
description: 'Use when independent proposals on a contested decision need cross-critique before choosing, reusing the original authors. Not for parallel multi-stance investigation: use council.'
---

# Cross critique

Run a Round 2 adversarial cross-examination among `>=2` authors of genuinely independent Round 1 proposals on a contested decision, followed by an anonymized independent final judge. Read-only chat synthesis only; stop upfront if Round 1 lacked independence, proposals already agree, or the answer is directly verifiable.

## Cross-examination and anonymous judge

1. Require `>=2` independent Round 1 proposals, decision question + criteria, Round 1 author subagents (seeding replacements with reduced-fidelity disclosure if unavailable), and a separate final judge.
2. Anonymize and condense proposals (`Proposal A`, `B`, `C`) and send each Round 1 author only the rival proposals to critique across four points: where each rival beats the author's approach, risks/edge cases/bad assumptions, whether the author's pick changes and why, and ranked confidence (re-prompting thin critiques once, then marking `non-convergent`). Note Round 2 is author cross-examination, not cold review.
3. Dispatch an anonymous cold judge who wrote none of the proposals (stripping author identities and confidence tone): For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Report `not run` with zero recommendation if the judge fails twice, and never re-rank the judge's output in the parent.
4. Return the judge's evidence-weighted ranking (or `not run`), Round 2 author mind-changes/convergence, sharpest objection per option, survival rationale against criteria, remaining risks/unknowns/confidence, and judge two-axis isolation.
