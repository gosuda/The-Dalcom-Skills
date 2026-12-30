# Repository guidelines

## Overview

`gosuda/The-Dalcom-Skills` publishes DStack from `catalog/plugins.json` and `plugins/dstack-*/skills/*/` across nine marketplaces. `AGENTS.md` governs agent execution, `CONTRIBUTING.md` maintainer workflow, and `SOUL.md` design trade-offs.

Execute explicit requirements with the smallest complete change in scope; ask only on material ambiguity, scope changes, or required human gates.

- Never force-push, rewrite published history, or push to `main`, default, protected, or unverified refs.
- Requested publication or hosted feedback repair authorizes verified new/fast-forward feature pushes, PR/MR create/edit, replies, and post-read-back thread resolution; leave disputes open.
- Ask before breaking unmigrated out-of-scope consumers, discarding data/history, forking, changing credentials, spending, external assessments, deploying, releasing, or merging.

## Architecture and generation

- `catalog/plugins.json`: sole plugin catalog and `releaseVersion`.
- `plugins/<plugin>/skills/<slug>/SKILL.md`: authored skills (optional `references/`, `scripts/`).
- `system-prompt-baseline.md`: canonical doctrine embedded from the second `<role>` line in `plugins/dstack-core/output-styles/*.md`.
- `just render`: runs `render-skill-manifests.mjs`, `sync-knowledge-copies.mjs`, `render-plugin-surfaces.mjs`, `render-skill-index.mjs`, and `sync-baseline.py`. Never hand-edit generated manifests, registries, plugin `README.md`/`LICENSE`/`NOTICE`/`plugin.yaml`/`__init__.py`, `agents/openai.yaml`, `docs/specs/skill-index.md`, or output-style tails.
- Skill changes must update `plugins/dstack-core/skills/dstack-guide/SKILL.md` or `references/dstack-*.md` in the same change, keeping `(user only)` on `disable-model-invocation: true` skills.

## Commands

- `just render`: regenerate manifests, mirrored copies, plugin surfaces, skill index, and baseline cascade.
- `just check`: run `.pre-commit-config.yaml` hooks (`prek run --all-files`).
- `just validate-skills`: `gh skill publish --dry-run`.
- `just check-offline`: `python3 scripts/check-skill-scripts.py --offline-verify`.
- `just check-mcp`: `node scripts/check-mcp-handshake.mjs`.
- `just sync-carriers` / `just sync-carriers-check`: sync/verify `~/.codex/AGENTS.md` and `~/.omp/agent/AGENTS.md`.

## Conventions and QA

- Offensive programming and atomic breaking-driven cutovers: parse once at trust boundaries, assert internal invariants fail-fast with zero fallbacks, migrate all in-scope callers with zero shims, reduce state-space entropy, and omit explanatory comments (keep legal notices, required rustdoc/invariants, evidence rows, and `// SAFETY:`).
- Diagrams: D2 rendered to SVG, never Mermaid.
- Skill frontmatter: strict YAML (`name` == slug; trigger-led `description` unless `disable-model-invocation: true`; single-quote scalars containing `: `).
- Voice gate (`scripts/check-voice.py`): straight ASCII quotes, sentence-case headings, no bold-label runs, no dense em/en-dashes, no banned AI filler.
- Runtime: Node ESM (`.mjs`, zero npm deps) and Python 3.9+.
- Bump patch `releaseVersion` in `catalog/plugins.json`, `CONTRIBUTING.md`, and `README.md` on skill, output-style, manifest, or attribution changes, then run `just render`.
- Tests & reviews: keep only invariant/adversarial tests with independent oracles (reject snapshot/source-text pins); spawn a new read-only reviewer, never self-review, and record `not run` if unavailable.
