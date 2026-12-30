# Agent briefs

Write durable contract briefs for `ready-for-agent` items. Specify end-state behavioral contracts, type/interface invariants, offensive boundary rules, and falsifiable consumer-seam acceptance criteria with independent rebuild-surviving oracles—never procedural step scripts, mock-echo tests, silent fallbacks, or brittle file:line numbers. When changing an in-scope contract, require atomic caller cutover with zero compatibility shims.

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
- [ ] <zero legacy callers or shims when replacing an in-scope shape>
Out of scope: <explicit exclusions>
```

Reject any brief missing category, current-vs-desired contract, boundary/invariant rules, independent-oracle criteria, or scope exclusions, or micromanaging line-number edits.
