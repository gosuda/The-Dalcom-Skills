---
name: size-the-run
description: 'Use when a run could be over- or under-powered, before dispatching a subagent, or the user asks how hard to think about a task. Recommends one tier and effort level. Not for executing the sized task.'
---

# Size the run

Recommend the cheapest sufficient `(capability tier, effort level)` pair, dial-shift triggers, and required proof surface for a concrete work unit without mutating files, configs, VCS, credentials, or remotes or executing the task.

## Sizing procedure

1. Require a concrete statable work unit (ask the caller to bound vague goals; default thin risk signals explicitly to `standard` + `measured`; report oscillation if repeated assessments flip without new evidence).
2. Score risk across six axes (risk beats line count): ownership boundaries crossed, reversibility/blast radius, safety/privacy risk, ambiguity/synthesis load, research/adversarial review need, and wrong-answer cost.
3. Pick tier (`fast`: local mechanical/reversible with cheap complete checks; `standard`: repo-grounded coding/drafting; `frontier`: architecture, high ambiguity, security/release risk, costly wrong premise) and independent deliberation effort (`glance`, `measured`, `thorough`, `exhaustive`).
4. Return prose rationale, up/down triggers per dial, proof surface, and this exact block:

```text
recommended_tier: fast|standard|frontier
recommended_effort: glance|measured|thorough|exhaustive
rationale: <one sentence, covering both dials>
move_up_if: <signals that would justify a stronger tier or higher effort>
move_down_if: <signals that would justify a cheaper tier or lower effort>
proof_surface: <verification still required>
```
