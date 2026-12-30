# Depth review output template

Group findings by severity (`### P0 -- Critical` through `### P3 -- Low`, omitting empty levels). Use ASCII only (`->`, `--`), escape `\|` inside table cells, number findings sequentially across sections, and cite `file:line`.

```markdown
## Code Review Results

Scope: <base> -> <head> (<N> files, <M> lines)
Intent: <one-line summary>
Mode: depth
Personas: <comma-separated list>

### P0 -- Critical

| # | File | Issue | Persona | Confidence |
|---|------|-------|---------|------------|
| 1 | `path.rb:42` | Missing account ownership scope | security | high |

- #1 -- Unscoped lookup exposes cross-account records. Scope to `current_account`.

### Actionable Findings

| # | File | Issue | Route | Notes |
|---|------|-------|-------|-------|
| 1 | `path.rb:42` | Ownership check missing | `gated -> audit-project` | Caller decides |

### Pre-existing Issues

| # | File | Issue | Persona |
|---|------|-------|---------|
| 1 | `path.rb:12` | Broad rescue masks auth error | correctness |

### Coverage

- Passes: returned vs `not run`
- Mutations: zero file or remote writes
- Suppressed, residual risks, testing gaps

---

> Verdict: Ready with fixes
> Reasoning: 1 critical issue requires fix before merge.
> Fix order: P0 ownership check -> remaining items
```
