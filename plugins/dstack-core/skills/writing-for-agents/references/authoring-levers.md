# Authoring levers

## Pointers, loads, and hierarchy
- Context pointers (skill `description` lines, `AGENTS.md` links) spend permanent context load on every turn to spare full-document load; user-only docs without pointers spend human cognitive load instead. Prune pointers hardest: lead with the trigger word, one trigger per branch, zero body-identity restatement.
- Hierarchy: inline ordered primary steps that every run executes; co-locate each concept's definition, rules, and caveats under one heading; disclose branch-specific reference catalogs behind sharp pointers so reference bulk never buries execution steps.

## Finish lines, splits, tokens, and pruning
- Completion criteria control thoroughness: vague bounds cause agents to rush toward visible later steps. Demand concrete verification per item; split sequences across subagent/handoff boundaries only when rushing persists despite sharp criteria, and split skills by invocation only when an independent trigger justifies permanent description cost.
- Leading tokens: reuse compact pretraining concepts consistently across prompts, pointers, and code rather than coining jargon or reciting negative prose.
- Single-home pruning: keep one authoritative place per rule (including manifests, configs, and `--help`). Cache environment facts in prose only when lookup is costly or non-obvious, and delete no-op default instructions and stale defensive layers.
