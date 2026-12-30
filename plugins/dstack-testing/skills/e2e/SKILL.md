---
name: e2e
description: 'Use when user journeys must be proven end to end through the real running system, by authoring, running, or repairing e2e tests or by verifying a finished feature through its real entry point. Spends a stated budget and stops when it is spent. Not for a quick critical-path check with shortcuts to setup: use tests-advanced. Not for one rendered page: use browser-testing.'
---

# End-to-end testing

Prove high-value user journeys end-to-end against a locally started or disposable real stack (real entry point, services, migrations, and database; wire-contract fakes only for external third-party boundaries such as payments/SMS, explicitly listed), writing only e2e tests/seeds/harness files and evidence while reporting product defects with reproductions instead of patching product source. Tear down owned handles/ports/data dirs on exit; never touch production, shared environments, or live credentials.

## Budgets, independent oracles, and execution

Record caller budgets (or defaults: `5` journeys, `2` test/harness repair attempts per journey, `2` unchanged flake reruns per failure, `3` full-suite runs; halt `budget-spent` rather than raising any line). Require runnable local stack commands (else `environment-blocked`) and use the manifest's existing e2e runner (else project-language entry-point script; never install unasked frameworks).
1. Rank journeys by user loss (money/data -> auth/core value -> settings/edges), writing `(start state, user-handle steps, observable outcome)` and listing unbudgeted journeys.
2. Require an independent oracle outside the tested code path (second-interface DB/API read, emitted webhook/file, hand-computed value, or second-session view) plus a named fault caught; cut journeys lacking an independent oracle (never relying on snapshots, status 200, or absent errors alone).
3. Preflight pinned runtimes/ports, boot the real stack with isolated run data (polling readiness `<=2m`, else `environment-blocked`), drive only public roles/labels/endpoints/CLI commands (testing rapid concurrent live-view updates and condition timeouts without fixed sleeps), and force each journey to fail once by omitting its decisive step (sharpening or cutting any test that still passes).
4. Classify failures into `Test defect` (repair within budget), `Flake` (fix root race/state or mark `flake-suspect`), `Product defect` (keep failing test + reproduction), or `Environment failure` (`environment-blocked`).

Return allowed-vs-spent budget, per-journey table (`pass|product-defect|flake-suspect|test-defect|cut|not-reached`, oracle, fault caught, fail-once proof), listed external fakes, written files + rerun commands, product defects, omitted journeys, and overall verdict (`pass|defects-found|partial|budget-spent|environment-blocked`).
