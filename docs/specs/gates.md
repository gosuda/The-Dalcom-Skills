# Gates and generators

Every file under `scripts/` is either a generator that writes derived files from one authored source, a gate that proves an invariant over the whole tree, or a shared helper module imported by them (`plugin-surfaces.mjs`, `carriers.py`). This document says what each one
reads, what it writes or proves, how to run it, and how to read a failure. It is written against the
scripts as they stand in the tree; when a script and this page disagree, the script is right and this
page has drifted.

`.pre-commit-config.yaml` is the gate list. This page explains the entries; it does not own their
order or their membership, because a second copy of that list drifted twice before it was cut.

## Running the set

| Command | What runs |
|---|---|
| `just render` | `render-skill-manifests.mjs`, then `node scripts/sync-knowledge-copies.mjs`, then `render-plugin-surfaces.mjs`, then `render-skill-index.mjs`, then `python3 scripts/sync-baseline.py`, in that order |
| `just check` | `prek run --all-files`: every hook in `.pre-commit-config.yaml` |
| `just verify` | `just check`, then `gh skill publish --dry-run` |
| `just check-mcp` | `node scripts/check-mcp-handshake.mjs`: a separate live probe of configured MCP servers, outside `just check` and `just verify` |
| `just sync-carriers` | `sync-carriers.py`, rewriting each external carrier's shared sections from the baseline |
| `just sync-carriers-check` | `sync-carriers.py --check`: the planned rewrites plus the `check-carriers` audit |

CI runs the live probe after `just check`. `node scripts/check-mcp-handshake.mjs --self-test` uses
local peers and an offline package stub, so it checks test behavior without replacing the live probe.

Every local hook carries `pass_filenames: false` and `always_run: true`, so each gate audits the
whole tree on every commit no matter which files were touched. Expect the full set to take a few
seconds.

The scripts need no package manager. Every `.mjs` imports only `node:` builtins and local project modules (chiefly `./plugin-surfaces.mjs`); every `.py` imports only the standard library and local project modules (chiefly `carriers.py`). There are no external package dependencies, so each one runs directly when `prek` or `just` is absent:

```shell
node scripts/check-plugin-surfaces.mjs
python3 scripts/check-skill-frontmatter.py
```

Each `.mjs` hook runs `node`. Each `.py` hook except `check-voice-self-test` runs whichever `python3` the machine has.
`check-voice-self-test` runs in a pre-commit-managed Python 3.9 environment (`language: python`,
`language_version: python3.9`), so the voice gate and its `draw.py` dependency start on the
supported minimum no matter which `python3` the host carries. `check-skill-frontmatter.py --self-test`
proves the gate itself still parses on Python 3.9 before it checks anything else.

One hook writes. `sync-baseline` runs without `--check`, so when an output style has drifted it
rewrites the file, prints `synced <path>`, and exits 1 to fail the commit. Stage the repaired styles
and commit again; the second run is clean. `just check` can therefore leave the tree modified, and
`git status` shows what it repaired.

## Generators

Each generator has a `--check` mode that diffs its output against the tree and exits 1 on drift
instead of writing. The hooks run the check modes of all but `sync-baseline`, which repairs in
place; `just render` runs the write modes of the in-tree generators. `sync-carriers` is
manual: a hook that rewrote home-directory files on every commit would fire on machines with no
carriers to repair. Its `--self-test` is a hook, because the planner has shipped a wrong overlay
rule and the fixtures catch that without touching a live carrier.

### render-skill-manifests.mjs

Derives `plugins/<plugin>/skills/<slug>/agents/openai.yaml` from each `SKILL.md` frontmatter. The
file carries two fields under `interface` and one top-level policy field:

| Field | Derivation |
|---|---|
| `display_name` | The frontmatter `name`, split on hyphens and title-cased, with an in-script acronym table (`api` to `API`, `mcp` to `MCP`, and so on) and a whole-name literal table (`agents-md` to `AGENTS.md`) |
| `short_description` | The first sentence of `description`, emitted whole. A sentence longer than 1024 characters is cut at its last clause boundary |
| `policy.allow_implicit_invocation` | `false` when `disable-model-invocation` is unquoted `true`, `True`, or `TRUE`; `true` when it is unquoted `false`, `False`, or `FALSE`, or absent (missing means implicit eligibility), read through the shared reader in `plugin-surfaces.mjs`; a quoted boolean or a duplicate `disable-model-invocation` entry is invalid |

A `short_description` under 25 characters is an error, not a warning: the first sentence is where a
skill states its trigger, and a fragment that short states none.

The 64 character ceiling the generator once imposed was a local choice, not an Agent Plugins requirement. The Codex skill parser in `codex-rs/skills/src/interface.rs` resolves `interface.short_description` against `MAX_DESCRIPTION_LEN = 1024` and only warns above that. The upstream `openai.yaml` reference calls 25 to 64 characters a soft "for quick scanning" guideline, not an enforced limit. Cutting a sentence at 64 characters left dangling conjunctions, articles, prepositions, and mid-clause fragments on the user-facing surface, so the first sentence is now emitted in full. The defensive 1024 cap cuts at the last clause boundary (comma, semicolon, colon, or spaced dash) at or before 1024, strips trailing punctuation, and falls back to the last space. Then, the longest observed first sentence was 342 characters, so the cap branch was unreachable.

`--only <slug>[,<slug>...]` limits the run to named skills, which is how a fixture is checked while
the tree is mid-edit. Any other invocation processes every skill the catalog reaches.

Run `node scripts/render-skill-manifests.mjs --self-test` before write mode. It renders synthetic
skills with explicit enable, explicit disable, and no invocation setting, checks the YAML booleans,
and rejects quoted booleans, duplicate entries, and other non-boolean values. The test uses a temporary catalog and does not rewrite repository
manifests.

### sync-knowledge-copies.mjs

The generator copies the baseline's single `Autonomy:` line below each skill title. It uses the entry's LF or CRLF line ending. `--check` reports missing, stale or duplicate policy lines without modifying the file.

Mirrors authored canonical sources into destination skills as byte-identical copies with source permissions preserved. `grill-core` is canonical for `gitlab-mr.py`, mirrored to `gate-and-merge`, `reviews` and `parallel-review`, and for `get-pr-comments`, `get-thread-for-comment`, `reply-to-pr-thread` and `resolve-pr-thread`, mirrored to `gate-and-merge`. `grill-core` `list-pr-targets.py`, the PR selector, is mirrored to `autowatch`, `ci-fix`, `resolve`, `resolve-merge-conflicts`, `resolve-pr-comments` and `review-fix-loop`. `autowatch` `provider_pacing.py` is mirrored to `parallel-review` and `automaintain`. `ci-fix` `inspect_branch_ci.py`, `inspect_pr_checks.py` and `inspect_mr_checks.py` are mirrored into their consuming bundles across `dstack-core`, `dstack-git`, `dstack-run` and `dstack-infra`. The three shared performance references `zero-copy-and-allocation.md`, `simd-vectorization.md` and `concurrency-design.md` flow one way from `optimize-extremely/references/` to `optimize/references/` and `fastopt/references/`. `autopilot/references/drift.md` flows to `autowatch/references/drift.md`, and `autopilot/references/assumption-failure.md` flows to `subagent-driven/references/assumption-failure.md`. The native stack intake in `resolve/references/stack-intake.md` is mirrored to `resolve-pr-comments/references/stack-intake.md`.

`commit-push-pr/references/routine-writes.md` supplies the decision rules for hosted operations. Each consuming skill loads its own generated copy before acting. Edit only the source in `commit-push-pr`.

Direction is strictly one-way: canonical sources are authored and never overwritten; destinations are generated mirrors. Default mode writes missing or drifted destinations with exact source bytes and preserves source permissions (`chmod` matching source mode). `--check` reports missing or drifted files and exits 1 without writing, which is how the pre-commit hook runs it.

| Exit | Meaning |
|---|---|
| 0 | All destinations exist, match canonical source bytes, and match executable mode; or updated in write mode |
| 1 | Drift under `--check` (missing or differing files), or an unreadable file |
| 2 | Invalid command-line arguments |

### render-plugin-surfaces.mjs

Writes every file that `catalog/plugins.json` owns. The renderers live in `plugin-surfaces.mjs`,
which the checks import too, so one module defines both what is generated and what is verified.

| Output | Per | Notes |
|---|---|---|
| `.claude-plugin/marketplace.json` | tree | Active registry with a string source; Codex parses this file today, so each entry carries policy |
| `.codex-plugin/marketplace.json` | tree | Separate forward-compat registry with a source path object; inert today because Codex's candidate list has no .codex-plugin/ entry |
| `.cursor-plugin/marketplace.json` | tree | |
| `.grok-plugin/marketplace.json` | tree | Local source spelled `{"type": "local", "path"}` |
| `.kimi-plugin/marketplace.json` | tree | Sources read `../plugins/<id>`, resolved against `.kimi-plugin/` |
| `.antigravity-plugin/marketplace.json` | tree | |
| `.omp-plugin/marketplace.json` | tree | Same field set as Cursor; omp reads it before `.claude-plugin/` |
| `.devin-plugin/plugin.json` | tree | Devin root meta-plugin; disables direct skill loading and requires every catalog plugin |
| `.claude-plugin/plugin.json` | plugin | Adds `mcpServers` when `mcp.json` exists and `outputStyles` when `output-styles/` exists |
| `.codex-plugin/plugin.json` | plugin | No `$schema`; adds `mcpServers: "./mcp.json"` when `mcp.json` exists |
| `.cursor-plugin/plugin.json` | plugin | Identity only |
| `.grok-plugin/plugin.json` | plugin | Adds `mcpServers: "./mcp.json"` when `mcp.json` exists |
| `.kimi-plugin/plugin.json` | plugin | Always declares `skills: "./skills"`; when mcp.json exists, inlines its mcpServers map |
| `.antigravity-plugin/plugin.json` | plugin | Adds `mcpServers: "./mcp.json"` when `mcp.json` exists |
| `.omp-plugin/plugin.json` | plugin | Adds `mcpServers: "./mcp.json"` when `mcp.json` exists; no `outputStyles` |
| `.devin-plugin/plugin.json` | plugin | Devin manifest; declares `mcpServers: "mcp.json"` when `mcp.json` exists |
| `plugin.yaml`, `__init__.py` | plugin | Hermes Agent manifest and entry point; `__init__.py` is identical across plugins |
| `README.md`, `LICENSE`, `NOTICE` | plugin | README lists the skills; LICENSE and NOTICE are byte copies of the root `LICENSE` and `licenses/NOTICE` |
| The plugin table, the skills-in-plugins sentence, and the largest-plugins sentence in the root `README.md` | tree | Those three spans are generated; the rest is authored. |

The run reports `plugin surfaces match (<files> files, <plugins> plugins)` when clean. On drift it
lists each file and ends with `run: just render`.

Loading the catalog is itself a check. `loadCatalog` throws, and the process exits 1, when the
`schema` is not `odin-plugin-catalog/v1`, when an entry's `index` is out of sequence, when an `id`
repeats, when `directory` is not `plugins/<id>`, or when an `id` falls outside the name grammar
every harness accepts: 1 to 64 characters, lowercase alphanumerics and hyphens, alphanumeric at both
ends, no `--`, no periods.

### render-skill-index.mjs

Writes `docs/specs/skill-index.md`: one row per skill, sorted by slug, naming its plugin and
category. `--check` diffs against the file and exits 1 on drift. The hook runs the check mode; `just
render` writes it.

### sync-baseline.py

Regenerates the doctrine cascade at the end of every file in `plugins/dstack-core/output-styles/`.
Each style is a persona preamble followed by a byte-identical copy of `system-prompt-baseline.md`
from its `<role>` line onward. The split point is the style's second whole-line `<role>`: the first
opens the persona voice, the second opens the canonical charter.

| Exit | Meaning |
|---|---|
| 0 | Every style matches |
| 1 | With `--check`, drift was found and named; without it, drifted styles were rewritten |
| 2 | `system-prompt-baseline.md` is missing, or a style has fewer than two `<role>` lines |

A style with one `<role>` line is refused rather than rewritten, because the generator cannot tell
the persona from the charter and would emit a file with no preamble or a doubled one.

File arguments are accepted and filtered to the styles directory, which is how the hook tolerates
being handed every staged path.

A crashed run exits 2. It must not share the rewrite exit 1. The render recipe treats exit
1 as success.

### sync-carriers.py

Rewrites each external harness carrier's shared doctrine sections from `system-prompt-baseline.md`
and leaves the four tool-layer sections alone. The carriers live in the home directory of whoever
runs the harness, so this is a manual command (`just sync-carriers`), never a rewrite hook.

`--check` reports planned inserts and rewrites, then runs the `check-carriers.py` audit on the
would-be result. An unknown section, a missing tool-layer tag, a duplicate shared section, or a
malformed overlay therefore fails even when the shared bodies already match. A missing carrier is
skipped; an existing path that is not a regular file is an error.

The rewriter loads `check-carriers.py` by path. The hyphen in the file name blocks a plain import.

A dangling symlink counts as unusable, not absent. It fails as a symlink instead of skipping as missing.

A carrier may hold one `<role>` overlay above the canonical block. If only the overlay is present,
the planner inserts the canonical block after it rather than rewriting the overlay. `--self-test`
proves the overlay shape, the audit reuse, non-file overrides, missing and dangling CLI paths,
unchanged targets, and a regular surviving carrier that still reports drift, using synthetic
fixtures so a machine with no carrier still runs it and the fixtures never modify a live carrier.

Any other missing section enters at the `<code_tools>` line. Entries at one offset keep baseline order.

## Checks

### check-plugin-surfaces.mjs

The structural gate over the plugin tree. Byte drift belongs to `render-plugin-surfaces --check`;
this script holds the invariants no renderer can restate.

| Invariant | Failure text |
|---|---|
| No retired surface exists: `package.json`, `catalog/skill-membership.json`, `plugins/<id>/plugin.json`, the retired package, distribution, and mirror generators under `scripts/`, a root `skills/` or `packages/` directory, and `.agents/` | `retired surface present: <path>` |
| Every `plugins/` directory is a catalog entry and every entry has a directory | `catalog entries without a directory` or `plugin directories without a catalog entry` |
| Every plugin has at least one skill | `<id>: no skills` |
| All eight dotdir manifests exist, parse, and carry `name` equal to the catalog `id` | `<id>: missing <dotdir>/plugin.json` or `name is X, catalog id is Y` |
| `.codex-plugin/plugin.json` declares no `$schema` | `must not declare $schema` |
| `.kimi-plugin/plugin.json` declares `skills` | `must declare skills` |
| A plugin shipping `mcp.json` declares `mcpServers: "./mcp.json"` in its Codex, Grok, and omp manifests and `mcpServers: "mcp.json"` in its Devin manifest; this row lists only those lanes. Rendered manifests also carry the conditional ./mcp.json value in Claude and Antigravity manifests when mcp.json exists, inline the map for Kimi, and carry no mcpServers for Cursor. | `must declare mcpServers` |
| Every plugin carries the Hermes `plugin.yaml` and `__init__.py`, and `plugin.yaml` names the catalog `id` | `<id>: missing Hermes <file>` or `plugin.yaml name does not match the catalog id` |
| Every skill directory holds `SKILL.md` and no nested `SKILL.md` one level down | `missing SKILL.md` or `nested SKILL.md at <dir>/ never loads` |
| All seven registries exist, list exactly as many plugins as the catalog, and every entry source is a repository path: string sources start with `./plugins/` (`../plugins/` for Kimi), and object sources carry a path starting with `./plugins/` | `missing registry`, `N plugins, catalog has M`, or `source is not a repository path` |
| The root Devin meta-plugin exists, carries the release version, disables direct skills, names no MCP servers, and requires every catalog plugin in catalog order | `missing root .devin-plugin/plugin.json`, `must disable direct skill loading`, or `requiredPlugins does not list every catalog plugin in order` |

The name-parity rule exists because Codex resolves a plugin's namespace from the dotdir manifest list
alone. Eight dotdir manifests with different names load one plugin's components under another's namespace,
and nothing else reports it.

Retired surfaces stay listed because each one regrew at least once from a generator that outlived its purpose.

Historical passing output example (quoted): `plugin surfaces ok: 20 plugins, 330 skills`. The numbers in a live run are the catalog plugin count and skill total from the current tree, so the quoted counts are not current release evidence.

### check-skill-routes.mjs

Validates the metadata behind both install routes, `gh skill install <repo> plugins/<plugin>/skills/<slug>` and `plugin install <plugin>@dstack`. It checks that each `<dir>/SKILL.md` exists and that its frontmatter `name` equals the directory slug. It also checks quoting, description triggers, pointers, router mentions and generated display names. It does not execute either install, and it does not prove selection, complete router coverage, or user-only labels in the generated manifests.

| Check | Rule |
|---|---|
| Frontmatter | Present, terminated, and carrying `name` |
| Name | Equals the directory slug |
| Quoting | Any value containing `: ` is single-quoted; double quotes fail with their own message; strict YAML parsers reject an unquoted colon-space |
| Description | Present, at most 1024 characters (the Agent Skills limit), and stating a trigger unless `disable-model-invocation` is unquoted `true`, `True`, or `TRUE`; unquoted `false`, `False`, or `FALSE`, or absent, does not exempt it |
| Display name | Unique across every generated `agents/openai.yaml`, so no two skills share a label in a harness picker |
| Pointer | Every `Not for <x>: use <slug>` pointer names an existing skill, directly or through a slug glob such as `from-*-perspective`; an article after `use`, as in `use the mewt CLI`, is prose, not a pointer |
| Router mentions | Every `` `/skill:<slug>` `` in the dstack-guide router and its references names an existing skill, so retiring or renaming a skill forces the router to follow in the same change; a skill absent from the router passes, so no route gate proves full guide coverage; add a new skill to the router in the same change |

A trigger is one of these phrases, case-insensitive, with the trailing space load-bearing: `use when `,
`use this `, `use for `, `use to `, `use after `, `use on `, `use during `, `runs /`, `invoked `,
`invoke `, `asks to `, `asks for `, `says `. Without the space, a "not for X, use ..." pointer
such as "use to-greenfield" would match `use to` and pass a description that never states its own
trigger. A bare imperative such as "Design non-trivial code" says what the skill does and never
when to reach for it, so it fails.

The display-name check reads the generated `agents/openai.yaml`, so a freshly added skill fails this
gate with `missing display_name` until `just render` has run.

Each failure class reports its first five instances and a total.

`--self-test` runs the pointer and router-mention checks against planted descriptions and mentions and
exits non-zero unless it catches every dangling one and passes the valid ones. A built-in structural
parser reads the frontmatter: flat keys only, hyphenated keys such as
`disable-model-invocation` included. Flow styles, multi-line scalars, and sequences are outside its
scope; strict YAML parsing belongs to `check-skill-frontmatter.py`.

### check-egm.mjs

Checks registered independent-review owners and scans authored skill and reference Markdown.
It reads the skill body after frontmatter, ignores fenced examples, and keeps inline code.
It skips the exact vendored paths named by the voice checker and audits authored files beside them.
Findings include a path, line, and rule.
`--self-test` uses a synthetic catalog; it does not prove runtime isolation.
The self-test and the default catalog scan are independent surfaces: a synthetic pass does not prove the catalog clean, and neither surface proves runtime isolation. The full scan and fixture checks run in `just check`, and the catalog scan requires every registered owner and required evaluator reference to exist; a missing or unreadable required input fails closed (exit 1) rather than passing.

The checker uses Python 3's standard-library runpy to read the vendored-path inventory from check-voice.py.

### check-skill-frontmatter.py

Proves each frontmatter parses under a strict YAML parser, using the standard library only. The
manifest generator brackets single-quoted scalars with `lastIndexOf("'")`, so an unescaped
apostrophe passes it silently and then fails `gh skill publish` with `yaml: did not find expected
key`. This gate closes that hole.

It does so without reimplementing YAML, because the frontmatter shape is closed: one flat mapping,
keys from a fixed set, each value a plain or quoted scalar on one line. Anything outside that shape
fails and names what it saw, so an author introducing a new value form is told to extend the checker
rather than passing unnoticed.

| Rule | Detail |
|---|---|
| Keys | Only `name`, `description`, `disable-model-invocation`, `argument-hint`, `allowed-tools`; `name` and `description` required; no duplicates |
| Shape | No indented continuation lines; `key:value` without a space after the colon is one plain scalar, not an entry |
| Single-quoted | `''` is one apostrophe; anything else after a lone `'` is content after the closing quote |
| Double-quoted | Only the YAML 1.2 escapes; `\x`, `\u`, `\U` take exactly 2, 4, 8 hex digits |
| Plain | May not start with an indicator character, contain `: ` or ` #`, or end with `:` |

The `metadata` key the Agent Skills specification allows is rejected here, so a skill that needs it
has to widen `ALLOWED_KEYS` first.

The gate parses on Python 3.9, the oldest interpreter a contributor may carry. A backslash in an f-string field is a SyntaxError below 3.12, and this exact form shipped here once. `ast.parse(feature_version=...)` misses it, because the flag does not downgrade the f-string tokenizer. The self-test therefore checks both halves: grammar newer than 3.9, and backslashes in f-string fields.

`--self-test` runs the inline fixtures for the scalar rules and the compatibility rules, then exits
before the tree scan. Fixtures are string literals rather than files because every tracked markdown
file is gated by `check-voice`, and a fixture carrying a defect by design would need an ignored
directory the gates can see.

The f-string check is measured on Python 3.9 and 3.14, thirteen cases on each, with zero wrong verdicts. It does not slice the field by node position, because positions are unreliable below 3.12 and the slice catches legal backslashes in the literal part. It does not unparse the field, because unparsing drops a line continuation and reports a false pass.

### check-voice.py

Enforces the measurable half of [`docs/specs/voice.md`](voice.md): five formatting tells, of which bold runs and dash runs are density-based and the title-case, banned-word, and curly-quote checks reject individual matches. Fenced
blocks and inline code spans are stripped first, so a shell flag or a sample never trips a gate,
and hiding prose in backticks to silence a finding is gaming the gate.

| Gate | Trips at |
|---|---|
| Bold run | Consecutive lines opening with a bold span: 2 when at least two are colon-bearing labels, 5 otherwise |
| Dash run | 5 em or en dashes inside 600 characters |
| Title-case heading | A minor word capitalized past the first position and followed by another capitalized word |
| Banned words | The filler senses of `delve`, `leverage`, `seamless`, `underscore`, plus `holistic` and `synergy` |
| Curly quotes | Any of the four |

Scope is every markdown file the git index tracks, generated files included, minus the
pinned verbatim-upstream inventory `VENDORED_UPSTREAM`, plus two external carriers named
in `carriers.py`: `~/.codex/AGENTS.md` and `~/.omp/agent/AGENTS.md`. An absent
carrier is skipped with a notice. A carrier that exists but cannot be written is still gated and
fails the run if it carries findings, because they cannot be repaired from here. Passing file
arguments gates only those files, including a vendored path named explicitly.

Scope comes from the index on purpose; `docs/specs/voice.md` (Scope) records the untracked-tree
incident that motivates this rule.
When `git` is missing or the path is not a work tree, the gate exits 1 rather than falling back to a
walk that would change its scope silently.

The inventory is the 92 byte-identical fate assets (78 cards, 12 houses,
`INTERPRETATION_GUIDE.md`, `TECHNICAL_CONTEXT_LENSES.md`) pinned in
`plugins/dstack-planning/skills/let-fate-decide/references/SOURCE-MAP.md` ("Files to copy
byte-identically") from `trailofbits/skills` at `2be6433b39e009cd2b6fd3be1895f6b1faa5af9a`,
loaded via standard library `runpy` from the skill's public `expected_asset_files()`
(`scripts/draw.py`). It is an exact path set, not a directory or suffix exclusion, so a new
file under the fate skill stays gated. The skill's authored files (`SKILL.md`, `agents/draw.md`,
`SOURCE-MAP.md` itself) stay gated, and byte preservation remains the draw script's `--verify`
proof, not this gate.

A finding in a generated file, such as a plugin README, names the generator as the defect site.

Passing output: `voice ok <N> files`. `--self-test` runs classification and target-selection cases. These include tracked, ignored, untracked, and explicitly named paths, carrier presence, vendor exclusions, and authored sibling files.

Ignored files are never targets, and untracked files are never targets. The self-test proves both with a live witness. It checks that the index returns nothing for an existing ignored path. It checks that an untracked markdown file stays out of the target set even when the file carries findings.

### check-carriers.py

Proves the two external harness carriers hold the canonical shared doctrine. Sections are the
whole-line `<tag>` to `</tag>` blocks of `system-prompt-baseline.md`, compared byte for byte, with
line endings preserved so a CRLF carrier cannot pass an LF baseline.

Tags match on whole lines only. A substring match starts on a tag name inside prose and reports drift that is not there. A style-clean carrier can still carry wrong doctrine, so the voice gate cannot stand in for this check. A green run does not assert whether a carrier may hold rules the baseline lacks.

Four sections are the harness tool layer and are exempt from comparison but required to be present:
`git`, `directives`, `code_tools`, `thinking`. The gate prints this bound on every run, because
doctrine written inside those four is outside what a green run asserts.

CONTRIBUTING.md orders this split, in its External harness carriers section. It tells each carrier to keep its harness-specific tool layer and tool names. Codex shells out through rtk, while omp and Claude Code use native file tools.

| Carrier shape | Verdict |
|---|---|
| A shared section matches | Counted |
| A shared section is absent or differs | Failure |
| A shared section appears twice, even with identical copies | Failure; a consumer has no rule for which copy wins |
| A section the baseline does not define | Failure |
| A tool-layer section is absent | Failure |
| One extra `<role>` block above the canonical one | Allowed; the omp carrier prepends a persona overlay this way |
| A `<role>` below the canonical one, or two overlays | Failure |

The overlay sits above the charter role and states that it overrules the cascade on identity conflict. Only one overlay is allowed, because any extra block still steers behavior.

When neither carrier is installed the gate prints a notice and exits 0, so a contributor who uses
neither harness is not blocked. `--self-test` builds every drift shape synthetically from the
baseline and proves each is caught, so it runs identically on a machine with no carrier.

The carriers are edited in place and never committed from this repository. The baseline generator
does not update them. A doctrine change means editing `system-prompt-baseline.md`, running
`sync-baseline.py`, then `just sync-carriers` so the two external carriers pick up the shared
sections. `check-carriers.py` and `just sync-carriers-check` both have to be green.

### check-mcp-handshake.mjs

The default command reads each catalog plugin's `mcp.json`, starts the configured servers, checks
initialization, and cleans up their process groups.

`--self-test` uses local protocol peers plus an offline npm package-stub case, so it proves probe
behavior without a configured server or network access. It covers both wire formats, invalid results,
pinning, RPC errors, crashes, timeouts, cleanup, usage errors, and interrupts.

Invalid CLI arguments exit 2. A failed live probe or self-test exits 1.
`just check-mcp` and CI run the live probe; it is not a pre-commit hook. The self-test cannot show that a configured server initializes, because it runs local peers and a stub instead.

### check-skill-scripts.py

`just check` runs `just check-offline` before the hooks. The offline target runs the manifest,
MCP and compound self-tests, then discovers Python and Node regression suites under `scripts/tests`.
The live MCP probe remains a separate hosted step. A timed-out suite fails and names its command.
The default limit is 120 seconds per suite.

The summary counts executed suites as passes plus failures. A missing PyTorch import can skip
only the ordinary comparator self-check. `just check-cpu` requires that comparator to pass.

Compile-, syntax-, and self-checks shipped skill executables before commit. This gates shipped executables; it is not a test suite. `--self-test` flags planted defects, and the hook pair runs the gate plus its fixtures.

It compiles every tracked Python file under `plugins/` and `scripts/`. It runs `bash -n`
on every tracked shell script under `plugins/`. A file counts as shell when it carries a shell
shebang or a `.sh` suffix. It runs each shipped `--self-check`, covering
`plugins/dstack-core/skills/grill-core/scripts/list-pr-targets.py`,
`plugins/dstack-core/skills/ci-fix/scripts/inspect_branch_ci.py`,
`plugins/dstack-core/skills/autowatch/scripts/provider_pacing.py`,
`plugins/dstack-core/skills/grill-core/scripts/gitlab-mr.py`, and
`plugins/dstack-git/skills/gate-and-merge/scripts/merge-queue.py` (all required to pass)
plus `plugins/dstack-performance/skills/cpu-kernel-authoring/scripts/benchmark_cpu.py` (skip
exit 2 when heavyweight imports are absent). A missing heavyweight
import prints a skip only for entries declaring a skip exit code, never a failure.
The gate's independent FP8 model check does not need torch. It compares the pinned pairs, then checks every other encoding against an independent float oracle. The pinned pairs come from the hardware verified run: zero, one flushed subnormal, one, two, and both NaN signs.
E4M3 subnormals are representable in BF16. The taught kernels flush them by design. For the hex masks, it verifies that both reference snippets contain each required value as an integer token: letter casing and leading zeros do not matter, a valid integer suffix is allowed, and a longer value or a mask inside a comment does not count, so this is not an exact-spelling or substring search for `0x7F` or `0x7FC0`. This token check does not compile the snippets.
The separate `benchmark_cpu.py --self-check` exercises the structured comparator with torch; when torch is missing, it exits 2 and the gate reports a skip, not a pass. `--self-test` checks a valid FP8 snippet, omits each required constant in turn, compares the numeric model with its independent float oracle, and plants Python and shell syntax faults.

The pacing CLI reads a single response record and outputs `allow`, `wait`, `reconcile`, or `block`. `allow` and `wait` exit 0; `reconcile` and `block` exit 1; malformed input exits 2. The GitLab comment commands require an expected head and read back a receipt. `comment-diff` checks an added line; unsupported positions belong in a summary. Run both scripts with `--self-check` for offline tests. Those tests do not contact a forge.

The `list-pr-targets.py` selector accepts `--provider github --state open --stack https://github.com/OWNER/REPO/stack/N` or `--repo OWNER/REPO --stack N`, where N is the stack number and stack N is not PR N. Run from the bundle that ships the script, it fetches and bounds discovery and performs no remote writes. `--include-drafts --include-all-open` retains all eligible targets, but execution requires an exact `--trust-head ID:FULL_HEX_SHA` pin or a true credential-free, network-denied `--sandboxed` process. In addition to `actionable_targets`, `skipped_clean`, `skipped_drafts`, `skipped_untrusted_heads`, `execution_waves`, and `coverage`, a stack run returns `stack.number,stack.base_ref,stack.url,stack.members`. Open waves derive only from a same-repository edge where a child `base_ref` equals a candidate `head_ref`, so a fork head ref alone never forms a parent. Trust runs before the draft bucket, so an untrusted draft lands in `skipped_untrusted_heads`, while a trusted or sandboxed draft without `--include-drafts` lands in `skipped_drafts`. The offline self-check `python3 plugins/dstack-core/skills/grill-core/scripts/list-pr-targets.py --self-check` is required by `check-skill-scripts.py` and proves no live forge state. Canonical registration is the required offline self-check `python3 plugins/dstack-git/skills/gate-and-merge/scripts/merge-queue.py --self-check`.

## Shared modules

### plugin-surfaces.mjs

`plugin-surfaces.mjs` renders every distribution surface from `catalog/plugins.json`.
The catalog is the only record of plugin identity.
No source is published to a package registry.
Every source is a repository-relative path.

Seven registry-backed harness lanes share one catalog entry.
Each lane owns one root registry and one manifest per plugin.
Hermes owns no registry file.
Install one Hermes plugin with `hermes plugins install <repo>/plugins/<id>`.

| Lane | Registry | Per-plugin manifest |
|---|---|---|
| Claude Code | `.claude-plugin/marketplace.json` | `plugins/<id>/.claude-plugin/plugin.json` |
| Codex | `.codex-plugin/marketplace.json` | `plugins/<id>/.codex-plugin/plugin.json` |
| Cursor | `.cursor-plugin/marketplace.json` | `plugins/<id>/.cursor-plugin/plugin.json` |
| Grok | `.grok-plugin/marketplace.json` | `plugins/<id>/.grok-plugin/plugin.json` |
| Kimi | `.kimi-plugin/marketplace.json` | `plugins/<id>/.kimi-plugin/plugin.json` |
| Antigravity | `.antigravity-plugin/marketplace.json` | `plugins/<id>/.antigravity-plugin/plugin.json` |
| omp | `.omp-plugin/marketplace.json` | `plugins/<id>/.omp-plugin/plugin.json` |
| Devin | `.devin-plugin/plugin.json` | `plugins/<id>/.devin-plugin/plugin.json` |
| Hermes | none | `plugins/<id>/plugin.yaml` plus `plugins/<id>/__init__.py` |

A dotdir manifest declares only what the harness default does not resolve.
Kimi defaults to a root `SKILL.md` fallback, so `skills` is mandatory there.
Codex and Grok default to the dotted `.mcp.json`, so `mcpServers` is explicit there.
omp defaults to `skills/` and the dotted `.mcp.json`, so `mcpServers` is explicit there too.
Devin defaults to `skills/` inside each module, while the root meta-plugin declares `skills: []`
because its skills arrive through dependencies; its dotless `mcp.json` convention applies only to
Agent Plugins root manifests, so `mcpServers` is explicit in each module.
Claude Code defaults to `skills/`, Codex defaults to `./skills`, and Grok defaults
to `skills/`.
Cursor discovers `skills/` and the dotless `mcp.json` by default.

Codex reads `.claude-plugin/marketplace.json` today.
`MARKETPLACE_MANIFEST_RELATIVE_PATHS` in `codex-rs/core-plugins/src/marketplace.rs`
holds no `.codex-plugin/` entry, so the Codex registry here is forward-compat and
inert today.

`loadCatalog` accepts an `id` of 1 to 64 characters.
Use lowercase alphanumerics and hyphens, with alphanumerics at both ends.
Use no `--` and no period.
Grok and Kimi reject periods, so the shared grammar excludes them.

Every harness dotdir manifest carries the same `name`.
Codex resolves the plugin namespace from the dotdir list only
(`plugin_namespace_for_root_uri` in
`codex-rs/utils/plugins/src/plugin_namespace.rs`) and never from a root file.
Diverged names load one plugin's components under another plugin's namespace.
`check-plugin-surfaces.mjs` asserts the parity.

| Manifest | Rule | Reason |
|---|---|---|
| Claude Code | Omit `skills`. Point `mcpServers` at `./mcp.json` and `outputStyles` at `./output-styles` where each exists. | `skills` defaults to `skills/`. |
| Codex Legacy (`RawPluginManifest` in `codex-rs/core-plugins/src/manifest.rs`) | Omit `skills`. Omit `$schema`. Set `mcpServers` to `./mcp.json` where `mcp.json` exists. | The Legacy default is the dotted `.mcp.json`. `resolve_manifest_path` drops a value without the leading `./`. The published schemastore schema is closed and rejects `$schema`, while the Rust deserializer ignores it. |
| Cursor | Carry identity only. | Cursor discovers `skills/` and the dotless `mcp.json` by default. |
| Grok | Omit `skills`. Set `mcpServers` to `./mcp.json` where `mcp.json` exists. | Grok defaults to the dotted `.mcp.json`. |
| Kimi | Always declare `skills: "./skills"`. When `mcp.json` exists, inline its `mcpServers` map. Carry name only in `author`. | Without `skills` Kimi loads zero skills from `skills/`. Kimi's schema strips the non-standard `alwaysLoad` key instead of erroring. Kimi's `readAuthor` accepts no `url` field. |
| Antigravity | Omit `skills`. Set `mcpServers` to `./mcp.json` where `mcp.json` exists. | Skills default to `skills/`. |
| omp | Omit `skills` and `outputStyles`. Set `mcpServers` to `./mcp.json` where `mcp.json` exists. | omp reads `.omp-plugin/plugin.json` before `.claude-plugin/plugin.json`, and a declared `mcpServers` replaces the dotted `.mcp.json` default. omp has no output-style component. |
| Devin | In each module, omit `skills` and set `mcpServers` to `mcp.json` where `mcp.json` exists. In the root meta-plugin, set `skills` to `[]` and `requiredPlugins` to every module path. | Module skills default to `skills/`. Devin accepts declaration-file paths in `mcpServers`; its dotless `mcp.json` convention applies only to Agent Plugins root manifests. Devin has no output-style component. |
| Hermes `plugin.yaml` | Skip the harness dotdirs. Express every scalar as a JSON string. | A root Agent Plugins `plugin.json` flips Codex and Cursor into the retired portable format. YAML reads a JSON string as a double-quoted scalar. |

The Hermes entry point is identical in every plugin.
`register()` hands each `skills/<slug>/SKILL.md` to `ctx.register_skill`, which
namespaces it as `<plugin>:<slug>`.
It reads `description` with the same closed scalar grammar
`check-skill-frontmatter.py` enforces, so the skill index carries the routing
trigger without importing Hermes internals.

Each Claude marketplace entry carries `policy.authentication: "ON_USE"`.
Codex parses this registry too with a path-agnostic entry parser and would
otherwise default authentication to `ON_INSTALL`.

Claude marketplace entries use a string source starting with `./`.
Codex marketplace entries use a separate source object with local source and path keys, and Grok spells its local source as `{"type": "local", "path"}`.
Each object path resolves against its marketplace root and, as emitted, starts with `./` and stays inside the repository. The renderer source does not show whether the Codex or Grok parsers reject `..` or absolute paths.
Grok `owner` carries name only because `IndexOwner` has no `url` field.
Kimi resolves a relative source against the registry directory, so the source
climbs one level to `../plugins/<id>`.
Kimi entries key by `id`; the other lanes key by `name`.
Consume it from a local clone with `/plugins marketplace <clone>/.kimi-plugin/marketplace.json`.
Kimi cannot install a GitHub repository subdirectory, so its lane is the local clone.

`parseScalar` parses one single-line YAML scalar after `key:`.
`firstSentence` takes text up to the first period plus whitespace, else the whole value.
`tableCell` escapes backslashes and pipes and folds newlines to spaces, so a pipe
or newline in a trigger cannot split the row.
`skillTrigger` is the description first sentence, the trigger a human or a model routes on.
`repoSlug` derives the `gh skill install` owner and repo slug from the catalog
`repository` URL rather than a second literal that can drift.

`renderRootReadme` owns three spans in the root `README.md`: the plugin table, the
skills-in-plugins sentence, and the largest-plugins sentence. All other README prose
remains authored, and `renderRootReadme` replaces those three spans in the current file.
A hand-kept copy drifted: a category flip in `catalog/plugins.json` left the table
stale with every gate green.

### carriers.py

Names the two external harness carriers. Both live in the home directory of the user who
runs the harness. Git cannot list them, so each gate that touches them imports this list.
The entries are `~/.codex/AGENTS.md` and `~/.omp/agent/AGENTS.md`. `check-voice.py` holds
them to the voice contract. `check-carriers.py` holds them to the canonical doctrine. The
list uses `Path.home()`. A hardcoded absolute path once carried a username. It resolved to
nothing on other machines. The gate then skipped both carriers without a word. A gate that
needs another location takes it as an argument. It must not add a third copy of this list.

## Exit codes

| Script | 0 | 1 | 2 |
|---|---|---|---|
| `render-skill-manifests.mjs` | Written, or matched under `--check` | Generation error or drift | `--only` given no slug list |
| `sync-knowledge-copies.mjs` | Written, or matched under `--check` | Drift under `--check`, or an unreadable file | Bad arguments |
| `render-plugin-surfaces.mjs` | Written, or matched | Drift under `--check`; catalog failed to load | |
| `sync-baseline.py` | Clean | Drift; also after repairing in write mode | Canonical file or two-`<role>` layout missing |
| `render-skill-index.mjs` | Written, or matched under `--check` | Drift | |
| `sync-carriers.py` | Written, in sync, skipped missing, or self-test passed | Would change, audit failure, not a file, or self-test failure | Bad arguments |
| `check-plugin-surfaces.mjs` | Clean | Any invariant broken | |
| `check-skill-routes.mjs` | Clean | Any check failed | |
| `check-skill-frontmatter.py` | Clean, or self-test passed | Any failure, or a self-test fixture failed | |
| `check-voice.py` | Clean, or self-test passed | Findings, self-test failure, or git unavailable | |
| `check-carriers.py` | Clean or no carrier installed | Failures, missing baseline, or self-test failure | |
| `check-egm.mjs` | Scan is clean or self-test passed | Rule violation or unreadable required input | Invalid arguments |
| `check-mcp-handshake.mjs` | Live probe or `--self-test` passed | Probe or self-test failed | Invalid CLI arguments |

## Workflows

Adding a skill: create `plugins/<plugin>/skills/<slug>/SKILL.md` with `name` equal to `<slug>` and a
`description` whose first sentence states a trigger, run `just render` to generate its
`agents/openai.yaml`, refresh the plugin README, and refresh the skill index, then `just check`.
Nothing else records membership; the directory is the registry.

Adding a plugin: append an entry to `catalog/plugins.json` with the next `index`, an `id` in the
shared name grammar, and `directory` equal to `plugins/<id>`. Create at least one skill under it, run
`just render` to write its eight dotdir manifests, Hermes files, README, LICENSE, and NOTICE and to extend every registry
and the root README table, then `just check`.

Changing doctrine: edit `system-prompt-baseline.md`, run `python3 scripts/sync-baseline.py`, confirm
with `--check`, and commit the canonical file with all six styles. Then run `just sync-carriers` and
confirm with `just sync-carriers-check` and `check-carriers.py`.

Reading a failure: each gate names the file and the rule in its stderr lines and ends with a count.
A generator's drift message ends with the command that repairs it. A `retired surface present`
finding means a generator that should be dead has run again; delete the file and find what wrote it.
