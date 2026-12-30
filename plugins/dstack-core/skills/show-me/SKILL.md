---
name: show-me
description: 'Use when asked to show/diagram: comparison table, data record, metric card, stepper, mockup, numeric chart, interactive explainer. Modes: widget/chart/explainer. Not for persistent decision-log audits.'
---

# Show me

Render one self-contained inline chat visual (`<=2` views) carrying a concrete point: diagram/code view, `widget` (comparison table, data record, metric card, stepper, mockup), `chart` (numeric/series), or interactive `explainer`. Strictly read-only: refuse immediately if the request requires file writes, git, credentials, spending, or network/remote calls. Route unattended work trails to `show-me-your-work` (user only), standalone UI apps to `prototype`, concept lessons to `explain-concept`, and review walks to `show-review`.

## Selection, containment, and validation

Honor explicit `mode` (`widget`, `chart`, `explainer`) and requested/excluded diagram languages (returning bare fenced source when asked); otherwise route numeric series to `chart`, stateful controls to `explainer`, structured cards/tables/mockups to `widget`, and code/flow to the smallest view (pseudocode, call tree, component tree, file tree, Mermaid/nomnoml, or code block). Narrow overly broad topics first; validate untrusted chart data (`INVALID_DATA` / `UNSUPPORTED_TYPE` / `unsupported-pattern` / `ambiguous-concept` / `unrepresentable-interaction` stop cleanly).

Emit widget/chart HTML fragments and explainer HTML documents inside a single visualizer fence with zero surrounding prose and zero external URLs, CDNs, fonts, `fetch`, or `<iframe>`/`<object>`/`<embed>` (inline CSS custom properties, ARIA/alt attributes; zero `<script>` in widgets, one inline SVG/Canvas renderer script in charts). Parse explainers via DOM tooling (`jsdom` or equivalent) to verify every control binds a defined handler over declared state variables and `>=2` simulated transitions visibly update output (regenerating at most once on validation failure before returning `malformed-html` or `NON_CONVERGED`).
