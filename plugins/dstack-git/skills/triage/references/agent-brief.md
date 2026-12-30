# Writing agent briefs

An agent brief is the authoritative specification an agent works from when an item moves to `ready-for-agent`. For an issue that means building the change from nothing; for a pull request it means what is left to do to the existing diff: finish it, close gaps, or address review points. The original body and discussion are context; the brief is the contract.

## Principles

Durability over precision. The item may sit in `ready-for-agent` for days or weeks while the codebase changes, so write the brief to stay useful: describe interfaces, types, and behavioral contracts; name the types, function signatures, or configuration shapes the agent should look for or change. Never reference file paths or line numbers; they go stale.

Behavioral and invariant-driven, never procedural. Describe the end-state consumer contract, what untrusted inputs are parsed at the trust boundary, and which interior invariants must fail fast rather than degrade silently, never line-by-line patch steps. Good: parse the schedule at config load into a validated type, panic on impossible unvalidated interior states, and migrate all in-scope schedule callers cleanly with no legacy shim. Bad: open a named file, edit a named line, and add a fallback default.

Complete acceptance and rejection criteria. Every brief carries concrete, consumer-seam criteria with independent oracles that survive breaking-driven internal rebuilds, plus explicit rejection of compatibility shims, silent fallbacks, or mock-echo tests. Good: the list command with a stated flag returns well-formed output on success and typed rejection on invalid input with unchanged exit codes, and zero callers of the superseded shape remain. Bad: the feature works correctly.

Explicit scope boundaries. State what is out of scope so the agent never gold-plates or assumes adjacent features.

## Template

```markdown
## Agent Brief

**Category:** bug / enhancement
**Summary:** one-line description of what needs to happen

**Current behavior:**
What happens now. For bugs, the broken behavior. For enhancements, the status quo. For a pull request, the state of the diff and what remains.

**Desired behavior:**
What happens after the work is complete. Specific edge cases and error conditions included.

**Key interfaces:**
- `TypeName`: what needs to change and why
- `functionName()` return type: current versus desired behavior
- Configuration shape: any new options needed

**Invariants and boundary rules:**
- Trust boundary: what external input is parsed and rejected explicitly
- Interior invariant: what impossible states fail fast with zero silent fallback or compatibility shim

**Acceptance criteria:**
- [ ] Specific consumer-seam criterion 1 with independent oracle
- [ ] Specific consumer-seam criterion 2 (and zero legacy callers or shims remaining when replacing an in-scope shape)

**Out of scope:**
- Thing that must not be changed or addressed here
- Adjacent feature that seems related but is separate
```

## Bad brief

A brief with no category, a vague summary, file paths with line numbers, no acceptance criteria, no scope boundaries, and no current versus desired behavior distinction is rejected. Rewrite it before the item moves to `ready-for-agent`.
