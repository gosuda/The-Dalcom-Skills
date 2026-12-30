# Authoring procedure

Local skill-directory creation and modification workflow (zero unasked commits, installs, or remote writes).

1. Scope & deduplicate: classify (`create | port | rephrase | upgrade | merge | split`), define the general user job and exclusions, and search existing skills by trigger/result/method—deepening an existing owner unless both job and procedure are distinct.
2. Ground & license: read repo conventions, one strong neighbor, and all live inbound/outbound routes. On ports, inspect pinned upstream source and license, strip vendor/ceremony noise, and record required attribution in the repo's canonical notice file (`blocked` with no-reuse notice if license is absent).
3. Author minimalist structure: match lowercase-hyphenated directory and frontmatter `name`; write third-person routing `description` (triggers, outcome, nearest `Not for X: use <slug>`); write one chronological offensive/fail-fast procedure with explicit decisions, hard bans, and zero ceremonial tables; disclose branch-heavy data into one level of `references/` with explicit load triggers, contractual templates in `assets/`, and deterministic CLI helpers + tests in `scripts/` (never empty dirs).
4. Register, cut over, & validate: regenerate manifests/indexes, migrate every inbound/outbound route atomically while deleting absorbed directories/aliases/dead rows with zero shims, and run all metadata, route, voice, EGM, link, and script gates (repairing failures at source and probing cold discovery separately or marking discovery unverified).
