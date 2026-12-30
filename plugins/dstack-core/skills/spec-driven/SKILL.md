---
name: spec-driven
description: 'Use when starting a project or feature, requirements are unclear, or a change crosses modules. Also reviews a draft spec or plan, and takes an approved spec through planning and, when the request asks for it, the build. Not for executing an already approved plan: use autopilot.'
---

# Spec-driven development

Turn unclear or cross-module requirements into a staged-reviewed spec, a code-verified implementation plan, discrete tasks, and adversarial acceptance-driven local builds. Reversible local writes only; spec-only, plan-only, and review-only requests stop at their artifact without implementing. Already-approved plan execution routes to `autopilot`.

## 1. Capability map and spec drafting

Anchor the module/directory boundary first (flagging out-of-scope asks as spec gaps requiring explicit approval). Decompose multi-capability requests into a root capability map (build-ordered kebab-case module IDs, acyclic one-way dependencies, provider-owned contracts) before writing per-module specs. Surface assumptions and write the spec covering: Objective, executable Commands, Project structure, real Code style snippet, Testing strategy (confirmed public consumer seams with independent rebuild-surviving oracles), and three-tier Boundaries (`always do`, `ask first`, `never do`), reframing vague goals into testable criteria and favoring offensive boundary validation + direct breaking cutovers over shims.

## 2. Staged Goldfish review and gated build

Run isolated per-stage Goldfish review before advancing (stages 1-4 on specs, stage 5 on plans, plus stages 1-4 on any new plan design choices; review-only requests stop here and return findings): (1) YAGNI/code-search reuse/entropy zoom-out rejecting compatibility shims and defensive fallback layers past validated boundaries, (2) document-only paraphrase comprehension (unparaphrasable blocks; wrong paraphrase is a finding), (3) edge-case/coupling/contradiction critic, (4) re-zoom-out on stage 1-3 additions, (5) live-code readiness check on paths, symbols, signatures, test seams, and target write boundary. For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available.

Block build whenever spec or plan review is `not run` or incomplete, or when consequential ambiguity, changed premises, scope widening, or human reservations remain. Otherwise derive `<=5`-file ordered tasks with explicit acceptance criteria and build strictly inside the plan's file list: turn each criterion into a red failing attack first, implement until attacks hold without bending tests, update the spec first whenever decisions shift, and commit spec beside code.
