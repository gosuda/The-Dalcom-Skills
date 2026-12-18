# DStack Testing

DStack workflows for tests, properties, mutation, and behavioral verification. Install it with `claude plugin install dstack-testing@dstack` in Claude Code or `codex plugin add dstack-testing@dstack` in Codex; Claude Code invokes its skills as `/dstack-testing:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- User journeys through the real running stack: `/skill:e2e`; a fast critical-path check that skips and shortcuts setup and lists every skip: `/skill:e2e-light`.
- An unscripted search for defects under a charter: `/skill:exploratory-testing`.
- Resilience and capacity: real faults against a steady-state hypothesis, `/skill:chaos-testing`; latency percentiles and the rate where a service stops meeting its bar under open-loop load, `/skill:load-testing`; seeded whole-system simulation with injected faults for concurrent or distributed code, `/skill:simulation-testing`.
- No expected output to check against: output relations across related inputs, `/skill:metamorphic-testing`; one implementation against a reference over a corpus, `/skill:differential-testing`. An LLM feature or agent measured by tasks, graders, and repeated trials: `/skill:agent-evals`. Each of these nine skills spends a stated budget and stops when it is spent.
- Browser-rendered code and Electron UI: `/skill:browser-testing` tests affected routes and captures before-and-after UI evidence.
- CLI or TUI behavior with evidence: `/skill:control-cli`; a local build smoke test: `/skill:run-smoke-tests` (user only).
- Verification that keeps re-running untouched code: `/skill:reduce-testing-time`. Protocols and concurrent algorithms: `/skill:writing-tla-plus-specs`.
- Building a reusable project-local skill that states one property over a stated scope and checks it with a model checker, prover, or code verifier plus a rerun record: `/skill:formal-verification-skill`.
