---
name: figure-it-out
description: 'Use when non-trivial work should run a matched playbook to verified real-surface completion, or a bespoke workflow when none fits. Not for remote, credential changes, deploy, or irreversible changes outside a selected playbook whose outcome the initial request covers.'
---

# Figure it out

Classify non-trivial work by outcome against the 23 playbooks in `references/playbooks.md`, execute the matching playbook end-to-end against repo-native commands/conventions, or run a minimal bespoke workflow against a falsifiable real-product predicate when none fits. Enforce boundary parsing, fail-fast interior assertions, and direct in-scope breaking cutovers; prove completion on the real product surface rather than mocks, compilation, or worker claims.

Load `references/routine-writes.md` once before requested routine hosted actions (verified non-default unprotected feature pushes, requested PR/MR open/update, requested thread reply/resolve); preview and obtain explicit human approval for releases, deployments, credential changes, branch/worktree deletions, merges/landing, new forks, or irreversible actions.

## 1. Match playbook or build bespoke levers

Match one playbook per requested outcome (`investigation`, `bug-fix`, `perf-issue`, `hillclimb`, `runtime-forensics`, `trace-forensics`, `feature`, `refactoring`, `prototype`, `visual-parity`, `authoring-a-skill`, `eval`, `watch-for`, `shipping`, `autonomous-run`, `cloud-task-orchestrator`, `autopilot-full`, `autopilot-stack`, `session-pickup`, `pause-safely`, `multi-phase-plan`, `worktree-cleanup`, `opening-a-pr`), honoring valid explicit `playbook-name` overrides, halting on genuine outcome ambiguity or invalid names (listing the 23 valid names), and deferring to a playbook immediately if bespoke work later matches one.

- Matched playbook: state playbook, concrete target, and real-surface done check upfront; use host-native or established repo primitives (`references/playbooks.md`); reproduce defects on the human-facing surface first (measuring UI boxes and reusing existing tokens/registries; keeping explicit feature-flag rollouts inert when off; updating existing PRs without scratch files).
- Bespoke workflow (no playbook fits): define a falsifiable real-product predicate (halting on tautologies), list minimal ordered levers with inputs, expected outputs, and pre-write local rollback paths, execute each lever recording real output (stopping to revise on contradiction; halting `blocked` if a required mechanism is absent rather than inventing commands/APIs), and verify on the real product.

## 2. Recovery and handback

Keep failing checks visible, repair and rerun the real-surface check, or roll back local artifacts if left worse than found; never claim `done` on red or partial work. Return `status` (`done`, `blocked`, or `failed`), `playbook` (or bespoke predicate + lever outputs), `actions`, real-surface `verification`, remote `approval`/read-back records, and `next-action` when `blocked` or `failed`.
