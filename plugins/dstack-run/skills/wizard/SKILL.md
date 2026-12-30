---
name: wizard
description: 'Use when a human must perform steps only they can, such as provisioning infrastructure, entering credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover. Not for steps the agent can perform itself.'
---

# Wizard

Author a self-contained executable bash setup/migration wizard (`<target-repo>/scripts/setup-<topic>.sh` by default) from `<skill-dir>/scripts/wizard-template.sh` for human-driven browser, credential, and irreversible cutover steps. Static verification only: never execute the wizard, enter secrets, overwrite an existing target path (`path-collision`), or edit template library code above the stages marker.

## Scoping, authoring, and static verification

1. Read `.env*`, `README`, `docker-compose*`, framework configs, and `.github/workflows/*` (`secrets.*` and `vars.*`) cold without asking. Map ordered stages, value sources, destinations (`.env`, CI secret, both, or action-only), secret/public flags, and irreversible cutover boundaries; confirm the stage list with the user (`scope-unconfirmed` until confirmed) and verify every UI URL/click/command against official docs or user input (`unknown-step` if unresolved).
2. Fail fast if target path exists (`path-collision`). Copy `<skill-dir>/scripts/wizard-template.sh`, set honest `TOTAL_STAGES` and `TOTAL_MINUTES`, and author one single-purpose `stage` per step using `<skill-dir>/references/library-helpers.md` (`open` URL before prompt, `ask_secret`, `write_env`, `set_secret` matching `secrets.*` 1:1 or halting `secret-mismatch`, `confirm` before irreversible steps, `SKIPPED` warning on `gh-unready`, and zero untraced values `value-untraced`).
3. Run `bash -n <script>`, `shellcheck <script>` (when installed), and `chmod +x <script>`, fixing any static error (`syntax-failed`) before returning the executable script path, run command, and repeatable-commit vs ephemeral-delete disposition.
