# Agent briefs

Specification written when moving an issue or PR to `ready-for-agent`.

- Name interfaces, types, signatures, and end-state consumer contracts, never file paths or line numbers.
- State observable behavior, trust-boundary input rejection, and interior invariants that fail fast, never step-by-step edit instructions or silent fallbacks.
- State consumer-seam acceptance criteria with independent oracles that survive breaking-driven rebuilds, plus zero-shim rejection criteria.
- Bound out-of-scope items explicitly. Reject briefs missing category, current vs. desired behavior, invariants, acceptance criteria, or scope bounds.

```markdown
## Agent Brief

Category: bug | enhancement
Summary: <one-line outcome>
Current behavior: <broken behavior, status quo, or remaining PR gap>
Desired behavior: <target behavior including edge/error cases>
Key interfaces:
- `Symbol`: required contract change
Invariants and boundary rules:
- Trust boundary: external input parsed and rejected explicitly
- Interior invariant: impossible states fail fast with no silent fallback or compatibility shim
Acceptance criteria:
- [ ] Consumer-seam criterion with independent oracle
- [ ] Zero legacy callers or shims remain when replacing an in-scope shape
Out of scope:
- Excluded adjacent change
```
