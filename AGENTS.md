# Repository Guidelines

## Project overview

The Dalcom Skills (`gosuda/The-Dalcom-Skills`) publishes DStack from `catalog/plugins.json` and the authored skill tree for nine agent marketplaces and plugin layouts. `AGENTS.md` governs agent behavior; `CONTRIBUTING.md` governs maintainer workflow; `SOUL.md` records reasons behind project trade-offs.

Work from the maintainer's intent: read `CONTRIBUTING.md` before maintainer work and read `SOUL.md` for why project choices hold. Follow explicit requirements over defaults, name a conflict once, and never use a conflict to invent evidence, bypass a control, widen authority, or weaken a check. Choose the smallest complete change within agreed limits; ask before changing the outcome, constraints, acceptance criteria, stated preferences, or authority. When asked to record a confirmed preference, update "Choices we keep" in `SOUL.md` with context, choice, rejected alternative, and reason; never copy session logs or record inferences as rules.

Respect hard limits on every run:

- A skill match, convention, or prior request grants no new permission; never bypass security or host policy.
- Decide routine steps from the requested result, repository evidence and project conventions. Ask only about material uncertainty, a change of scope, or a required host or user checkpoint. Respect read-only and interactive requests.
- For requested publication or hosted feedback resolution, the parent performs verified new or fast-forward feature-branch pushes on the canonical repository or an existing writable fork, requested PR or MR creation or updates, in-scope replies and resolution of addressed threads without a second prompt. Verify the account, destination, protection, full revision and current discussion before each write. Check for duplicates, read each result back and leave disputes open.
- Obtain separate approval for the exact action, target, content and recovery limits before removing behavior in use, discarding data or history, creating a fork, changing credentials, spending, sharing an external assessment, deploying, releasing, landing, changing queue membership or taking another critical action.
- Never force-push, push to `main`, a default, protected or unverified ref, or rewrite published history, even with approval.

## Architecture and data flow

`catalog/plugins.json` (`schema: odin-plugin-catalog/v1`, `marketplace_name: dstack`) is the sole authored plugin catalog. Authored skill bodies live in `plugins/<plugin>/skills/<slug>/SKILL.md` (with optional `references/` and `scripts/`). Canonical shared doctrine lives in `system-prompt-baseline.md`. `just render` runs five deterministic generators in order:

1. `node scripts/render-skill-manifests.mjs` generates `plugins/<plugin>/skills/<slug>/agents/openai.yaml` from each `SKILL.md` frontmatter (`display_name`, first-sentence `short_description` <= 1024 chars, `allow_implicit_invocation` inverse of `disable-model-invocation`).
2. `node scripts/sync-knowledge-copies.mjs` mirrors shared scripts and references one-way (for example `grill-core/scripts/*`, `autowatch/scripts/provider_pacing.py`, `autopilot/references/drift.md` -> `autowatch`, `autopilot/references/assumption-failure.md` -> `subagent-driven`). Never edit a mirrored destination directly; edit its canonical source and run `just render`.
3. `node scripts/render-plugin-surfaces.mjs` renders root marketplaces (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.grok-plugin/`, `.kimi-plugin/`, `.omp-plugin/`, `.antigravity-plugin/`), root `.devin-plugin/plugin.json`, per-plugin dotdir manifests, per-plugin `LICENSE`, `NOTICE`, `plugin.yaml`, `__init__.py`, `README.md`, and the three generated spans in root `README.md`.
4. `node scripts/render-skill-index.mjs` regenerates `docs/specs/skill-index.md` sorted by slug.
5. `python3 scripts/sync-baseline.py` embeds `system-prompt-baseline.md` byte-identically after the second whole-line `<role>` tag in all six `plugins/dstack-core/output-styles/*.md` files.

External user-home carriers (`~/.codex/AGENTS.md` and `~/.omp/agent/AGENTS.md`, defined once in `scripts/carriers.py`) are not updated by `just render`; propagate shared doctrine changes there with `just sync-carriers` and verify with `just sync-carriers-check`.

Whenever you add, update, enhance, rename, move, fold, or remove any skill (including edits keeping the same name), update `plugins/dstack-core/skills/dstack-guide/SKILL.md` or its owning `references/dstack-*.md` in the same change. Clarify selection criteria, prerequisites, exclusions, or outputs; remove or replace retired routes; preserve exact adjacent `(user only)` markers for every skill with `disable-model-invocation: true`; verify a matching request, a near miss, and zero stale names. Formatting alone does not satisfy this rule; when `dstack-guide` itself changes, that substantive edit satisfies the rule without editing it again.

## Key directories

- `catalog/plugins.json`: canonical registry of all 20 plugins and `releaseVersion`.
- `plugins/dstack-<domain>/`: 20 plugin modules holding `skills/<slug>/SKILL.md`, optional `references/` and `scripts/`, generated `agents/openai.yaml`, and generated plugin manifests; `plugins/dstack-core/` also owns `output-styles/` (six styles) and the sole `mcp.json` (`repomix@1.19.0`).
- `scripts/`: 16 Node ESM and Python 3.9+ generators and gate scripts (`plugin-surfaces.mjs` and `carriers.py` are shared helpers; never duplicate them).
- `docs/guides/`: reader task guides (`first-change.md`, `invoke-skills.md`, `choose-work.md`).
- `docs/specs/`: authoritative specifications (`voice.md`, `gates.md`, `skill-lifecycle.md`, `distribution-surfaces.md`, `install-proof.md`, and generated `skill-index.md`).
- `licenses/NOTICE`: canonical third-party attribution copied to every plugin (`license` frontmatter is intentionally omitted per skill because provenance is mixed).

## Development commands

Run commands from the repository root (`Justfile`):

- `just render`: regenerate all skill manifests, mirrored copies, plugin surfaces, `docs/specs/skill-index.md`, and output-style doctrine embeds.
- `just check`: run `prek run --all-files` over every pre-commit hook in `.pre-commit-config.yaml`.
- `just validate-skills`: run `gh skill publish --dry-run` across all discovered skills.
- `just verify`: run `just check` followed by `just validate-skills`.
- `just check-mcp`: run `node scripts/check-mcp-handshake.mjs` live MCP stdio handshake probe.
- `just sync-carriers` and `just sync-carriers-check`: sync and check external carriers (`~/.codex/AGENTS.md`, `~/.omp/agent/AGENTS.md`).

Targeted gates when editing one surface:

- `python3 scripts/check-voice.py <files...>`: check authored Markdown against the voice contract.
- `node scripts/check-egm.mjs` and `node scripts/check-egm.mjs --self-test`: check independent reviewer handoffs and self-test fixtures.
- `node scripts/check-skill-routes.mjs` and `node scripts/check-skill-routes.mjs --self-test`: check routes, dangling pointers, and `disable-model-invocation` rules.
- `python3 scripts/check-skill-scripts.py`: syntax-check and self-check bundled skill scripts on Python 3.9+.

## Code conventions and common patterns

- Enforce offensive programming and breaking-driven replacement at the root: gather evidence before deciding, reproduce the fault class, parse untrusted input once at the trust boundary, trust validated types inside and fail fast (assert or panic) on violated internal invariants with no silent defaults or fallback branches, demolish bloated interiors and re-derive them from their consumer contracts when patching preserves entropy, migrate every in-scope caller in the same change, and leave no compatibility shim, forwarding adapter, alias, or speculative fix.
- Express intent in names, types, and control flow. Write no explanatory comments and remove commented-out code. Preserve legal notices, necessary rustdoc, module invariants, required clause identifiers, evidence rows, measured numbers, and minimal `// SAFETY:` comments where `undocumented_unsafe_blocks` is denied.
- Draw repository diagrams in D2 and render them to SVG. Never use Mermaid.
- Skill frontmatter (`plugins/*/skills/*/SKILL.md`): strict YAML with `name` (matching directory slug), `description`, and optional unquoted boolean `disable-model-invocation: true` for user-only skills. Model-invoked skills start with a trigger phrase such as `Use when `; every skill must state its runtime behavior locally without pointing to `AGENTS.md` or peer skills for missing method. An explicitly documented orchestration handoff may invoke a peer skill only when the caller names the trigger, exact subject and constraint handoff, authority boundary, and failure behavior.
- Voice gate (`docs/specs/voice.md`, enforced by `scripts/check-voice.py`): use straight ASCII quotes only, sentence-case headings (proper nouns only), no dense em/en-dash runs, no bold-label pseudo-lists (two colon-bearing bold leads fail), and no banned filler words.
- External tool claims in skills must be grounded on pages opened that day and include the date.
- `releaseVersion` is authored in `catalog/plugins.json`; on a bump, also update the version literals in `CONTRIBUTING.md` and the release-version sentence in the root `README.md`, then run `just render`; bump patch when shipping skill, output-style, manifest, or attribution changes, and do not bump for tooling-only, `AGENTS.md`, or `CONTRIBUTING.md` edits alone.

## Important files

- `AGENTS.md`: root agent contract and repository guidelines.
- `CONTRIBUTING.md`: maintainer workflow, versioning, carrier sync, and release policy.
- `SOUL.md`: project philosophy and "Choices we keep" trade-off register.
- `system-prompt-baseline.md`: canonical shared doctrine embedded in all six `output-styles/` files.
- `catalog/plugins.json`: single source of truth for plugin metadata and `releaseVersion`.
- `Justfile` and `.pre-commit-config.yaml`: canonical render and gate definitions.
- `.github/workflows/ci.yml`: CI job running `just check`, `just check-mcp`, and `git diff --exit-code`.
- `install.sh` and `install.ps1`: Bash and PowerShell multi-agent installers (`DSTACK_AGENTS`, `DSTACK_PLUGINS`).
- `scripts/plugin-surfaces.mjs`: shared catalog parser and surface renderer imported by all `.mjs` scripts.
- `plugins/dstack-core/skills/dstack-guide/SKILL.md`: master skill router (`references/dstack-*.md` for the other 19 plugins).

## Runtime and tooling preferences

- Node.js ESM (`.mjs`, zero npm dependencies for repo scripts; CI pins Node `26.15.0`).
- Python `3.9` minimum compatibility floor for `scripts/check-voice.py` and bundled skill scripts (`provider_pacing.py`, `list-pr-targets.py`, `inspect_*.py`); CI checks Python `3.9` and `3.15` via `uv` (`0.13.13`).
- `just` and `prek` drive local generation and verification; `gh` (`gh skill publish --dry-run`) validates Agent Skills discovery.
- Never hand-edit generated files (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.devin-plugin/`, `.omp-plugin/`, `.grok-plugin/`, `.kimi-plugin/`, `.antigravity-plugin/`, per-plugin `README.md`/`LICENSE`/`NOTICE`/`plugin.yaml`/`__init__.py`, `agents/openai.yaml`, `docs/specs/skill-index.md`, or output-style baseline embeds); edit the canonical source and run `just render`.

## Testing and QA

- Keep only independent invariant or adversarial checks at confirmed public consumer seams that catch distinct plausible faults and survive breaking-driven internal rebuilds and equivalent refactors. Prove each check fails on the fault and passes on correct behavior, and delete or rewrite implementation-coupled helper tests rather than keeping production shims for test access.
- Use fixtures for inputs and setup only, never as the expected answer. Reject snapshot oracles, literal pins, naive regression captures, mock echoes, and source-text assertions.
- Independent review isolation: whenever prior discussion could bias a decision, dispatch a new read-only reviewer with only the artifact or neutral brief, rubric, and source paths (omitting author rationale and earlier verdicts unless auditing that verdict). Record `parent-turn: verified | unverified` and `host-instructions: excluded | leaked (<carrier>)` separately; require a separate turn and neutral instructions; never substitute self-review. Retry a missing or invalid assessment once with a new reviewer; if neither is valid, report `not run`, keep adverse findings, and block only the dependent decision.
- Final verification gate: run `just check` (every pre-commit hook, including self-tests for voice, EGM, frontmatter, skill routes, carriers, and skill scripts), `just validate-skills`, `just check-mcp`, and `git diff --exit-code` on the final candidate before declaring done. Never present supplied counts as measurements, weaken a gate or lint, or invent a lint requirement; finish every authorized part without placeholders or deferrals, and report genuine permission or prerequisite blocks plainly with what would unblock them.
