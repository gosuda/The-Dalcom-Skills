# Shared persona contract (depth mode)

Dispatch payload: `<this file> + "\n\n---\n\n" + <persona prompt> + "\n\n---\n\nDIFF:\n" + <diff>`. Read-only reviewer: emit findings with `path:line` citations only; edit nothing. Empty `findings: []` is valid.

## Severity (by reachable behavioral impact)
- P0: reachable data loss/corruption, security breach, crash on valid/untrusted input, or unapproved break of an external/persisted contract.
- P1: wrong output on plausible input, resource exhaustion under expected load, swallowed failure, or unmigrated in-scope caller after a contract change.
- P2: uncommon-path degradation, untested changed branch, defensive fallback/compat shim masking invariants, or structural debt with a named defect path.
- P3: advisory style/naming/micro-tuning with no reachable defect.

## Action class & confidence
- Action: `safe` -> `apply` (single-site mechanical) | `gated` -> `audit-project` (multi-site/contract) | `manual` -> `none` (human fork) | `advisory` -> `none`.
- Confidence: `high` (cited failing input/path) | `med` (structural proof, no repro) | `low` (omit padding).

## Search & output schema
Filter out build/vendor trees, match AST signatures before grep, read targeted line ranges, stay within your lens, and output only:

```yaml
findings:
  - file: <path>
    line: <number>
    persona: <persona>
    title: <short>
    severity: P0 | P1 | P2 | P3
    behavioral-impact: <reachable failure or "none (advisory)">
    confidence: high | med | low
    action-class: safe | gated | manual | advisory
    suggested-route: apply | audit-project | none
    evidence: <path:line or one-line repro>
```
