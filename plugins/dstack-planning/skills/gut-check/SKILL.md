---
name: gut-check
description: 'Use when a user asks for a gut-check on a decision or action, or asks whether enough is known to proceed. Not for numeric confidence scoring.'
---

# Gut check

Assess whether a specific user-framed decision or action has enough evidence to proceed, returning prose `Known` facts, `Unknown` gaps (`Executable` vs `Blocked`), and one non-numeric verdict (`Proceed`, `Proceed with caveat`, `Pause`, or `Blocked`). Read-only by default; write one new local file only if explicitly requested (refusing existing paths rather than overwriting; delete file to roll back).

## Evidence partition and verdict table

1. Require an actionable user-framed decision or action (stop and ask if unframed or hidden workspace inputs block inspection; never simulate data, widen scope, emit numeric scores, or hedge gaps as "likely/probably fine").
2. Partition session-confirmed source facts, tool outputs, and explicit user statements (`Known`) against concrete missing credentials, files, assumptions, approvals, or tool access (`Unknown`), labeling every gap `Executable` (resolvable now by a concrete user step) or `Blocked` (requires unavailable external capability/dependency).
3. Emit `Known`, `Unknown`, and one justified terminal recommendation:
   - `Proceed`: zero or trivial gaps.
   - `Proceed with caveat`: only `Executable` non-decisive gaps, stated as factual caveats.
   - `Pause`: `>=1` decisive `Executable` gap, naming its concrete resolution step.
   - `Blocked`: `>=1` decisive `Blocked` gap, naming the missing capability or dependency plainly.
