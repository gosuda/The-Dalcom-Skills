# Agent briefs

Write durable contract briefs for `ready-for-agent` items. Specify end-state behavioral contracts, type/interface invariants, offensive boundary rules, and falsifiable acceptance criteria—never procedural step scripts or brittle file:line numbers. When changing an in-scope contract, require atomic caller cutover with zero compatibility shims.

```markdown
## Agent Brief

Category: bug | enhancement
Summary: <one-line end-state outcome>
Current behavior: <observed broken behavior, status quo, or remaining PR gap>
Desired contract & invariants: <target behavior, boundary validation, fail-fast invariants, edge/error cases>
Key interfaces: <types, signatures, or config shapes to cut over>
Acceptance criteria:
- [ ] <falsifiable consumer-seam check 1>
- [ ] <falsifiable consumer-seam check 2>
Out of scope: <explicit exclusions>
```

Reject any brief missing category, current-vs-desired contract, testable criteria, or scope exclusions, or micromanaging line-number edits.
