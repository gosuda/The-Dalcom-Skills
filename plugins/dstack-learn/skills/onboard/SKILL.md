---
name: onboard
description: 'Use when the user asks for onboarding, orientation, a repository tour, or where to start. Produces an evidence-backed seven-section map, deep-reads real files, and asks for the next move.'
---

# Onboard

Deliver a grounded repository orientation in chat. Mutate zero repo state unless the user explicitly asks to verify whether setup runs (which may produce local build/dependency output inside a 10-minute cap). Run no paid operations and label every inference `[INFERENCE]`.

## 1. Validate inputs and gather evidence

Require an existing repo root (default `cwd`) and depth in `{quick, normal, deep}` (default `normal`; optional focus steers deep-read and follow-ups). Reject invalid root or depth immediately without substituting paths.

Collect read-only evidence (recording unavailable classes explicitly rather than guessing):
- Root/workspace manifests (packages, languages, scripts, binaries, build config).
- Directory walk `<=3` levels deep inside repo root (skipping VCS, deps, build, cache, coverage).
- `README` and contributor/run docs (following one-line redirects).
- CI workflows, containers, service/process declarations, root deploy manifests.
- Git metadata when in a worktree (branch, origin, `HEAD`, shallow status, commit count, 180-day churn/contributors).
- Structural or source/manifest search for entry points, exports, call/import flow, and tests (never infer architecture from filenames alone; optional repo digest corroborates boundaries only).

## 2. Emit seven-section orientation

Output in exact order, citing observed files/conflicts:
1. What it does (`1-2` sentences from README/manifests).
2. Tech stack + CI.
3. Where execution starts (CLIs/binaries, app/server bootstrap, config, library exports, test/bench entry points).
4. Project structure, annotated (key directories and layout anomalies; no exhaustive tree dump).
5. Active development (180-day hotspots and owners).
6. Code health (evidenced drift, debris, or test gaps graded `HIGH` tool-proven, `MEDIUM` multi-signal, `LOW` `[INFERENCE]`).
7. Getting started: verbatim commands from manifests/CI/README only (never invent commands). Order prerequisites first (naming genuine doc cycles explicitly), label every snippet (`runnable source`, `command`, `illustrative output`, `pseudocode`) with source file, verify each distinct mode independently when setup execution is requested (running folded setup), and mark unrunnable snippets `blocked`, never `verified`.

## 3. Deep-read real code and prompt next move

Read 2-3 real files in order: primary entry point, central file of largest module, and representative test, tracing concrete imports/calls/targets. Close with one single-select next move (`Explore an area` recommended, `Trace a feature`, `Make a first change`, `Where can I help?`). Return `complete` only when root is valid, collection ran, `>=1` real source file was read, all commands are grounded, and the next-move prompt is shown; else return `blocked` naming the unmet predicate.
