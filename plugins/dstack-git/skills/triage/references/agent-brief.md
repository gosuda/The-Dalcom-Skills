# Agent briefs

Specification written when moving an issue or PR to `ready-for-agent`.

- Name interfaces, types, signatures, and behavioral contracts, never file paths or line numbers.
- State observable behavior and testable acceptance criteria, never step-by-step edit instructions.
- Bound out-of-scope items explicitly. Reject briefs missing category, current vs. desired behavior, acceptance criteria, or scope bounds.

```markdown
## Agent Brief

Category: bug | enhancement
Summary: <one-line outcome>
Current behavior: <broken behavior, status quo, or remaining PR gap>
Desired behavior: <target behavior including edge/error cases>
Key interfaces:
- `Symbol`: required contract change
Acceptance criteria:
- [ ] Testable criterion
Out of scope:
- Excluded adjacent change
```
