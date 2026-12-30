---
name: review-plugin-submission
description: 'Use when asked to review a plugin for marketplace readiness via a read-only audit of published quality gates. Not for reviewing a PR or code diff: use reviews.'
disable-model-invocation: true
---

# Review plugin submission

Audit a `plugin_root` directory read-only against optional `gate_rules_path` gates + prefix allowlists (or built-in `manifest-present`, `manifest-complete`, `file-valid` gates) and return a sectioned marketplace-readiness report in chat (`reviews` owns PR/diff reviews). Mutate zero files, VCS, credentials, or remotes.

## Mechanical walk, subjective cold review, and verdict rules

1. Parse `gate_rules_path` (named gates, pass criteria, exact fail messages, relative path-prefix allowlists) when supplied. Verify a manifest exists at `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `plugin.yaml`, or `plugin.json` containing valid lowercase alphanumeric-bounded kebab-case `name`, `version`, and `description` (failing fast on missing manifest/fields while continuing across per-file gate checks).
2. Walk in-scope files under `plugin_root` (following only symlinks resolving inside `plugin_root`; skipping binaries, `node_modules`, and hidden paths): check syntax, reject absolute paths, `..` escapes, missing declared components, or rule/skill/agent/command files lacking `name`/`description` frontmatter. Downgrade allowlist-matched violations to `Warnings` (gate still passes); record non-allowlisted hits as `FAIL` while evaluating remaining gates.
3. Keep mechanical checks in the parent and send custom/allowlist/subjective gate judgments to an isolated worker: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Any `not run` gate blocks `PASS`/`APPROVE` and withholds the overall recommendation until rechecked.
4. Emit `Summary`, `Gate results` (`PASS | FAIL | not run` + 1-line evidence + isolation), `Warnings`, and `Recommendation` (`APPROVE`, `APPROVE WITH WARNINGS`, `REJECT`, or withheld naming `not run` gates).
