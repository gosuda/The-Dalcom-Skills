# Depth review output template

Group findings by severity (never persona), omit empty severity sections, use ASCII only (`->`, `--`, escaped `\|` inside cells, no box-drawing or Unicode glyphs, no pasted diffs), and number findings sequentially once across all severity tables and `Actionable Findings`.

```markdown
## Code Review Results

**Scope:** <base -> head (files, lines)>
**Intent:** <one-line change summary>
**Mode:** depth
**Personas:** <executed personas and why conditional lenses fired>

### P0 -- Critical

| # | File | Issue | Persona | Confidence |
|---|------|-------|---------|------------|
| 1 | `path/file.ext:42` | Short reachable defect | security | high |

- **#1** -- Reachable failure mechanism and concrete fix.

### P1 -- High
### P2 -- Moderate
### P3 -- Low

### Actionable Findings

| # | File | Issue | Route | Notes |
|---|------|-------|-------|-------|
| 1 | `path/file.ext:42` | Short defect | `gated -> audit-project` | Routing note |

### Pre-existing Issues

| # | File | Issue | Persona |
|---|------|-------|---------|
| 1 | `path/file.ext:12` | Pre-existing defect | correctness |

### Coverage

- Passes returned: <list; name any `not run` persona>
- Isolation: `parent-turn: verified`; `host-instructions: excluded`
- Mutations: zero file or remote mutations
- Suppressed: <count of uncorroborated low-confidence items>
- Residual risks / testing gaps: <concise notes>

---

> **Verdict:** <Ready | Ready with fixes | Blocked>
>
> **Reasoning:** <1-2 sentences>
>
> **Fix order:** <P0 -> P1 -> P2>
```
