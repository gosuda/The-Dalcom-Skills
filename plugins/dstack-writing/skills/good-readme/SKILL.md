---
name: good-readme
description: 'Use when the user asks to create, rewrite, review, or polish an open-source README. Produces one evidence-backed README.md in a fixed section order and checks it with five gates. Not for remote, credential, publish, deploy, or irreversible changes.'
---

# Good README

Write or overhaul local `README.md` from verified repo facts, runnable commands, and measured proofs. Mutate only working-tree `README.md` (restoring prior bytes on partial write failure; previews/screenshots stay outside the working tree; zero remote writes, pushes, credentialed commands, or live DOM style injection).

## 1. Gather evidence and lock archetype

Read existing `README.md`, manifests (`package.json`, `go.mod`, `Cargo.toml`, `Package.swift`, `pyproject.toml`, etc.), entry points, `LICENSE`, and benchmarks. Never invent differentiators or numbers; ask the user or omit missing claims. Ask at most one question if audience/emphasis is unclear (`blocked: unresolvable-intent` if still unresolved) and resolve archetype (`library`, `CLI`, `web/service`, `desktop`) per `references/section-templates.md` (`blocked: unknown-archetype` if indeterminate).

## 2. Enforce fixed section order

1. Title block (no heading): project name, one-line tagline, proven badges only (`references/badges.md`), opening value/differentiator paragraph, bold-keyword evidence bullets, and 4-10 line illustrative snippet with output comment (add TOC after title block if `>2` screens).
2. `Install`: copy-pasteable commands derived strictly from manifests/release config (`no-install-path` if none exist).
3. `Quick start`: complete clean-machine path with one primary verified example per supported mode (CLI, library API, framework binding; never use one mode's output to claim another works).
4. Core sections: `Features` and `Usage`, then archetype sections from `references/section-templates.md`.
5. `Development`: setup, test, build, plus `Contributing` (or `CONTRIBUTING.md` link / one-line closed-contribution notice).
6. `License`: license name and full-text link.

Keep formatting skimmable: consistent headings, lists over walls of text, bold restricted to facts-list lead keywords plus `<=2` callout lines, language tags on every fence.

## 3. Verify rendered layout and run all five gates

For GitHub-rendered Markdown/SVGs/tables, verify read-only in Chromium on settled `article.markdown-body` (or disposable `pandoc --fail-if-warnings -f gfm -t html5` preview matching live `data-color-mode`/`data-*-theme`/`data-a11y-link-underlines`, labeled as preview): check `320px` `clientWidth`/`scrollWidth` on article, tables, and `<pre>`, `ariaSnapshot` link names, light/dark `axe-core` + `textDecorationLine` parity, keyboard Tab/ArrowRight/Enter/Space disclosure focus, DPR-accurate PNG crops, `gh repo view --json usesCustomOpenGraphImage,openGraphImageUrl` when checking social cards, and decoded `getBoundingClientRect()` widths on paired SVGs.

Sweep `references/quality-checklist.md`, then grade all five gates (`pass`, `fail`, or `blocked` with concrete findings):
1. `Commands`: all `Install` and `Quick start` commands (including folded setup) run cleanly against current repo.
2. `Code`: runnable samples compile/typecheck against named producer and revision; output/pseudocode labeled explicitly.
3. `Links`: relative files/fragments resolve; external links pass GET/HEAD; badges return HTTP 200 without shields `"invalid"`.
4. `Versions`: zero stale floors, hardcoded version drift, or `"coming soon"` on shipped features.
5. `Order`: exact 6-slot section sequence respected.

Return edited `README.md`, 5-gate table, unsourced/setup gaps if any, and terminal status (`done`, `done-with-fixes`, `non-converged`, or stop code).
