# Shared persona contract (depth mode)

Prepended to every persona prompt (`<contract> + "\n\n---\n\n" + <persona> + "\n\n---\n\nDIFF:\n" + <diff>`). Read-only: emit findings only, edit nothing, cite `path:line`, stay within your lens; empty findings is valid.

## Severity (by reachable behavioral impact)

- P0: data loss/corruption, security breach, crash on normal path, or broken shipped contract (ship-blocker).
- P1: wrong output on plausible input, resource exhaustion under expected load, or flag/edge contract break (fix before merge).
- P2: uncommon-path degradation, untested changed branch, or structural debt with a named future-defect path.
- P3: style, naming, or unmeasured micro-optimization with zero behavioral impact (advisory).

## Action class & confidence

- `action-class` -> `suggested-route`: `safe` (mechanical single-site) -> `apply`; `gated` (contract/multi-site) -> `audit-project`; `manual` (human design choice) -> `none`; `advisory` -> `none`.
- `confidence`: `high` (failing input/path cited), `med` (structural evidence, no repro), `low` (suspicion; do not pad).
- Search: filter out vendor/build paths, check signatures/callers structurally before grep, read targeted line ranges.

## Output

```
findings:
  - file: <path>
    line: <number>
    persona: <persona>
    title: <short>
    severity: P0 | P1 | P2 | P3
    behavioral-impact: <observable failure or "none (advisory)">
    confidence: high | med | low
    action-class: safe | gated | manual | advisory
    suggested-route: apply | audit-project | none
    evidence: <path:line or one-line repro>
```
