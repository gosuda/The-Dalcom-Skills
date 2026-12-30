# Repository guidelines

## Overview

`gosuda/The-Dalcom-Skills` publishes DStack from `catalog/plugins.json` and `plugins/dstack-*/skills/*/` across nine agent marketplaces. `AGENTS.md` governs agent behavior, `CONTRIBUTING.md` maintainer workflow, and `SOUL.md` design trade-offs.

Follow explicit requirements over defaults. Choose the smallest complete change in scope; ask only for material ambiguity, scope changes, or required checkpoints.

- Never force-push, rewrite published history, or push to `main`, default, protected, or unverified refs.
- For requested publication or hosted feedback repair, verify account, destination, protection, full OIDs, and discussion state, then push new or fast-forward feature refs, create or update the PR/MR, reply, and resolve addressed threads automatically. Leave disputes open.
- Require explicit approval for breaking out-of-scope consumers you cannot migrate, discarding data/history, creating forks, changing credentials, spending, external assessments, deploying, releasing, or merging.

## Architecture and generation

- `catalog/plugins.json`: sole plugin catalog and `releaseVersion`.
- `plugins/<plugin>/skills/<slug>/SKILL.md`: authored skills (optional `references/`, `scripts/`).
- `system-prompt-baseline.md`: canonical shared doctrine embedded after the second `<role>` line in `plugins/dstack-core/output-styles/*.md`.
- `just render` runs: `render-skill-manifests.mjs`, `sync-knowledge-copies.mjs`, `render-plugin-surfaces.mjs`, `render-skill-index.mjs`, and `sync-baseline.py`. Never hand-edit generated manifests, registries, plugin `README.md`/`LICENSE`/`NOTICE`/`plugin.yaml`/`__init__.py`, `agents/openai.yaml`, `docs/specs/skill-index.md`, or output-style tails.
- Whenever any skill changes, update `plugins/dstack-core/skills/dstack-guide/SKILL.md` or `references/dstack-*.md` in the same change, preserving `(user only)` markers for `disable-model-invocation: true`.

## Commands

- `just render`: regenerate manifests, mirrored copies, plugin surfaces, skill index, and baseline cascade.
- `just check`: run all `.pre-commit-config.yaml` hooks (`prek run --all-files`).
- `just validate-skills`: run `gh skill publish --dry-run`.
- `just check-offline`: run `python3 scripts/check-skill-scripts.py --offline-verify`.
- `just check-mcp`: run `node scripts/check-mcp-handshake.mjs`.
- `just sync-carriers` / `just sync-carriers-check`: sync and verify `~/.codex/AGENTS.md` and `~/.omp/agent/AGENTS.md`.

## Conventions and QA

- Enforce offensive programming, atomic breaking-driven cutovers across in-scope surfaces, and real entropy reduction: parse once at trust boundaries, fail fast on broken internal invariants with zero fallbacks, migrate all in-scope callers with zero shims or deprecation cycles, and write no explanatory comments (keep legal notices, required rustdoc/invariants, evidence rows, and `// SAFETY:` where required).
- Diagrams use D2 rendered to SVG, never Mermaid.
- Skill frontmatter: strict YAML (`name` matching slug, `description` starting with a trigger phrase unless `disable-model-invocation: true`). Single-quote scalars containing `: `.
- Voice gate (`scripts/check-voice.py`): straight ASCII quotes, sentence-case headings, no bold-label runs, no dense em/en-dash runs, no filler words.
- Runtime compatibility: Node ESM (`.mjs`, zero npm deps) and Python 3.9+ for gate/skill scripts.
- Bump patch `releaseVersion` in `catalog/plugins.json`, `CONTRIBUTING.md`, and `README.md` when shipping skill, output-style, manifest, or attribution changes, then run `just render`.
- Keep only invariant or adversarial tests with independent oracles; reject snapshot or source-text pins. For independent reviews, spawn a new read-only reviewer, never self-review, and record `not run` if unavailable.
