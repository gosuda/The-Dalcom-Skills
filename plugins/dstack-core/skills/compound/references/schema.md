# Canonical learning-record contract: `odin-learning/v1`

Sole owner: `compound`. Validated fail-closed by `scripts/validate-record.py` (which proves parser safety and schema validity, never whether an item merited capture; no narrative diaries, incident retellings, or session logs).

Format: UTF-8 Markdown (no BOM) with YAML frontmatter between exact `---` lines (no JSON frontmatter, tabs, or duplicate keys; spaces only; column-0 top keys; `: ` or `:\n` mappings; consistent `- ` block lists; plain, `'...'` [`''` escape], or `"..."` scalars; `#` comments at line start or after whitespace outside quotes).

## 1. Common fields and provenance

All records require `schema: odin-learning/v1`, `record_kind: rationale|solution`, and valid ISO calendar `date: YYYY-MM-DD` (capture date for direct captures; preserved source date for migrations, leaving missing/invalid dates `unmigrated`).

- `origin_records` (required non-empty list on migrated records; omitted on direct captures): items require `{path, sha256, migration_origin, historical}` where `path` is non-empty pre-cutover locator, `sha256` is pre-parse lowercase `^[0-9a-f]{64}$`, `migration_origin` is in `migration_origin_enum`, and `historical: true` is boolean `true`. Replacements preserve the deduplicated union of exact 4-tuples (missing tuples -> `unmigrated: provenance merge incomplete`).
- Legacy migration: unmarked files with compound fields + `source` + valid `date` -> `rationale` (`legacy-compound-v0`; unsupported `type` stays `unmigrated`; legacy `Context`/`Implication` move to body); unmarked files with solution required fields + valid `date` -> `solution` (`legacy-autolearn-v0`); others stay `unmigrated`. One-time operator field maps must be complete and previewed. Cross-branch conversion requires `consent:cross-branch` + lossless field/provenance/body mapping.

## 2. `record_kind: rationale`

Required: `type` (`pattern|caveat|reference|decision|concept|fix|lesson`; `caveat` is first-class), `confidence` (`high|medium|low`), `source` (non-empty string). Optional: `tags` (1..8 items matching `^[a-z0-9]+(-[a-z0-9]+)*$`), `status` (`active|stale|superseded`), `evidence` (`observed|corroborated|single-source|unknown`), `last_updated` (ISO date), `origin_records`. Forbids all solution-only fields.

Body (`assets/rationale-template.md`): `# <Invariant>` plus applicable `## Scope`, `## Enforcement`, `## Counterexample` sections only (delete empty sections; unobserved counterexample shapes use `unknown:`/`undefined:` in body prose only, never in YAML).

## 3. `record_kind: solution`

Required: `title`, `category` (`docs/solutions/<category>` matching `category_map`), `module`, `problem_type` (selects Bug vs Knowledge track; `best_practice` is knowledge fallback), `component`, `severity` (`critical|high|medium|low`). Forbids rationale `type` and `confidence`.
- Bug track (`bug_track` below) additionally requires `symptoms` (1..5 non-empty strings), `root_cause`, and `resolution_type` (all three are optional on Knowledge track; keep pre-existing fields on untouched docs).
- Optional: `applies_when` (1..5 strings), `tags` (1..8 hyphenated), `related_components` (non-empty strings), `status` (`active|stale`; `stale` without successor requires `stale_reason` + ISO `stale_date`), `last_updated`, `supersedes`, `evidence`, `origin_records`.
- Body (`assets/solution-template.md`): applicable `Invariant`, `Scope`, `Material Consequence`, `Enforcement`, `Counterexample` sections only (no empty placeholders).

## Machine contract

`scripts/validate-record.py` parses the block below verbatim; prose above and this block must stay synchronized.

```yaml
# machine-contract odin-learning/v1
schema_value: odin-learning/v1
record_kinds:
  - rationale
  - solution
rationale_required:
  - schema
  - record_kind
  - date
  - type
  - confidence
  - source
rationale_optional:
  - tags
  - status
  - evidence
  - last_updated
  - origin_records
rationale_type_enum:
  - pattern
  - caveat
  - reference
  - decision
  - concept
  - fix
  - lesson
rationale_confidence_enum:
  - high
  - medium
  - low
rationale_status_enum:
  - active
  - stale
  - superseded
rationale_evidence_enum:
  - observed
  - corroborated
  - single-source
  - unknown
solution_required:
  - schema
  - record_kind
  - date
  - title
  - category
  - module
  - problem_type
  - component
  - severity
solution_optional:
  - symptoms
  - root_cause
  - resolution_type
  - applies_when
  - tags
  - related_components
  - status
  - stale_reason
  - stale_date
  - last_updated
  - supersedes
  - evidence
  - origin_records
problem_type_enum:
  - build_error
  - test_failure
  - runtime_error
  - performance_issue
  - database_issue
  - security_issue
  - ui_bug
  - integration_issue
  - logic_error
  - best_practice
  - documentation_gap
  - workflow_issue
  - developer_experience
  - architecture_pattern
  - design_pattern
  - tooling_decision
  - convention
bug_track:
  - build_error
  - test_failure
  - runtime_error
  - performance_issue
  - database_issue
  - security_issue
  - ui_bug
  - integration_issue
  - logic_error
root_cause_enum:
  - missing_association
  - missing_include
  - missing_index
  - wrong_api
  - scope_issue
  - thread_violation
  - async_timing
  - memory_leak
  - config_error
  - logic_error
  - test_isolation
  - missing_validation
  - missing_permission
  - missing_workflow_step
  - inadequate_documentation
  - missing_tooling
  - incomplete_setup
resolution_type_enum:
  - code_fix
  - migration
  - config_change
  - test_fix
  - dependency_update
  - environment_setup
  - workflow_improvement
  - documentation_update
  - tooling_addition
  - seed_data_update
severity_enum:
  - critical
  - high
  - medium
  - low
category_enum:
  - build-errors
  - test-failures
  - runtime-errors
  - performance-issues
  - database-issues
  - security-issues
  - ui-bugs
  - integration-issues
  - logic-errors
  - best-practices
  - documentation-gaps
  - workflow-issues
  - developer-experience
  - architecture-patterns
  - design-patterns
  - tooling-decisions
  - conventions
solution_status_enum:
  - active
  - stale
solution_evidence_enum:
  - observed
  - corroborated
  - single-source
  - unknown
migration_origin_enum:
  - legacy-compound-v0
  - legacy-autolearn-v0
  - canonical-rationale-v1
  - canonical-solution-v1
origin_required:
  - path
  - sha256
  - migration_origin
  - historical
category_map:
  - build_error=build-errors
  - test_failure=test-failures
  - runtime_error=runtime-errors
  - performance_issue=performance-issues
  - database_issue=database-issues
  - security_issue=security-issues
  - ui_bug=ui-bugs
  - integration_issue=integration-issues
  - logic_error=logic-errors
  - best_practice=best-practices
  - documentation_gap=documentation-gaps
  - workflow_issue=workflow-issues
  - developer_experience=developer-experience
  - architecture_pattern=architecture-patterns
  - design_pattern=design-patterns
  - tooling_decision=tooling-decisions
  - convention=conventions
```

## Parser validation

Pass absolute path from the `compound` skill directory (`0` = valid, `1` = field error, `2` = usage/schema error; non-zero blocks writes):

```bash
python3 scripts/validate-record.py /path/to/repo/docs/solutions/<area>/<slug>.md
```
