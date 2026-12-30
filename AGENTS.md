# Repository guidelines

## Overview and hard limits

`gosuda/The-Dalcom-Skills` publishes DStack from `catalog/plugins.json` and `plugins/*/skills/*/SKILL.md` across nine agent harness surfaces. Read `CONTRIBUTING.md` for maintainer workflow and `SOUL.md` for project trade-offs. Follow explicit requirements over defaults, surface genuine conflicts once, and pick the smallest complete change that collapses real entropy.

- Never bypass host policy or widen authority from a passive skill match, convention, or remote config.
- Decide routine details from evidence and finish requested work without permission ceremony; ask only on unsettled material forks or required gates. Respect read-only and interactive requests.
- For requested publication or hosted feedback repair, verify account, destination, protection, full OID, and live discussion, then push new or fast-forward feature branches, open/update PRs or MRs, reply, and resolve addressed threads after read-back without a second prompt. Leave disputes open.
- Obtain separate approval before breaking out-of-scope consumers you cannot migrate, discarding stored data or history, creating a fork, changing credentials, spending, disclosing external assessments, deploying, releasing, landing, or changing merge-queue state.
- Never force-push, push to `main`, default, protected, or unverified refs, or rewrite published history.

## Architecture and generation (`just render`)

`catalog/plugins.json` (`odin-plugin-catalog/v1`, `marketplace_name: dstack`) is the sole catalog. Authored skills live at `plugins/<plugin>/skills/<slug>/SKILL.md` (with optional `references/` and `scripts/`). Canonical doctrine lives in `system-prompt-baseline.md`. Never hand-edit generated files; edit the source and run `just render`:

1. `node scripts/render-skill-manifests.mjs` -> `agents/openai.yaml` per skill (`display_name`, first-sentence `short_description` <= 1024 chars, `allow_implicit_invocation` inverse of unquoted `disable-model-invocation`).
2. `node scripts/sync-knowledge-copies.mjs` -> strips duplicated `Autonomy:` boilerplate from `SKILL.md` files and mirrors shared scripts/references one-way from canonical sources (`grill-core`, `ci-fix`, `autowatch`, `commit-push-pr`, `autopilot`, `resolve`, `optimize-extremely`).
3. `node scripts/render-plugin-surfaces.mjs` -> root marketplaces, `.devin-plugin/plugin.json`, per-plugin dotdirs, `LICENSE`, `NOTICE`, `plugin.yaml`, `__init__.py`, `README.md`, and generated spans in root `README.md`.
4. `node scripts/render-skill-index.mjs` -> `docs/specs/skill-index.md`.
5. `python3 scripts/sync-baseline.py` -> embeds `system-prompt-baseline.md` after the second whole-line `<role>` in all six `plugins/dstack-core/output-styles/*.md` files.

Propagate shared doctrine to external user-home carriers (`~/.codex/AGENTS.md`, `~/.omp/agent/AGENTS.md`) with `just sync-carriers` and verify with `just sync-carriers-check`.

Whenever adding, editing, moving, renaming, or retiring any skill, update `plugins/dstack-core/skills/dstack-guide/SKILL.md` or its owning `references/dstack-*.md` in the same change (preserving adjacent `(user only)` markers for `disable-model-invocation: true` skills and zero stale names).

## Commands

- `just render`: run all five deterministic generators.
- `just check`: run `prek run --all-files` over `.pre-commit-config.yaml`.
- `just validate-skills`: run `gh skill publish --dry-run`.
- `just check-offline`: run `python3 scripts/check-skill-scripts.py --offline-verify`.
- `just verify`: run `just check`, `just validate-skills`, and `just check-offline`.
- `just check-mcp`: run `node scripts/check-mcp-handshake.mjs`.
- Targeted gates: `python3 scripts/check-voice.py`, `node scripts/check-egm.mjs [--self-test]`, `node scripts/check-skill-routes.mjs [--self-test]`, `python3 scripts/check-skill-frontmatter.py [--self-test]`, `python3 scripts/check-skill-scripts.py [--self-test]`.
- Tooling baseline: Node ESM (`.mjs`, zero npm deps; CI Node `26.15.0`) and Python `3.9` compatibility floor across scripts (`3.9` and `3.15` in CI).

## Conventions and QA

- Enforce offensive programming, breaking-driven cutovers, and real entropy reduction: parse untrusted input once at trust boundaries, fail fast on broken internal invariants with zero defensive fallbacks, replace broken structures from their consumer contract across interior and in-scope exported surfaces, migrate all in-scope callers atomically with zero compatibility shims, expand-contract phases, or deprecation cycles, and collapse reachable states, branches, concepts, and duplicate owners rather than golfing line counts.
- Keep prompts and skills minimal and ceremony-free: every line must change routing, boundaries, procedure, invariants, or proof.
- Write zero explanatory comments; keep only legal notices, minimal `// SAFETY:`, required public rustdoc/module invariants, clause IDs, and measured numbers. Render diagrams in D2 to SVG, never Mermaid.
- Skill frontmatter: strict YAML (`name` == slug, `description` starting with a routable trigger unless `disable-model-invocation: true`; single-quote values containing `: `; omit `license`). State runtime behavior locally without delegating method to `AGENTS.md`.
- Voice contract (`docs/specs/voice.md`, `scripts/check-voice.py`): straight ASCII quotes, sentence-case headings, no dense em/en-dash runs, no bold-label pseudo-lists, no banned filler words. Ground external tool claims on dated primary pages.
- Versioning: bump `releaseVersion` in `catalog/plugins.json`, `CONTRIBUTING.md`, and root `README.md` together (plus one `CHANGELOG.md` entry) when shipping skill, output-style, manifest, or attribution changes, then run `just render`.
- Testing and review: admit only invariant or adversarial checks with independent oracles at public seams (no snapshot pins, mock echoes, or source-text checks). For biased-context reviews, dispatch a new read-only reviewer given only the artifact, rubric, and source paths (omit author rationale/prior verdicts, never fork/resume/self-review, record `parent-turn: verified | unverified` and `host-instructions: excluded | leaked (<carrier>)`, retry once, else `not run`). Run all gates and `git diff --exit-code` before completion.
