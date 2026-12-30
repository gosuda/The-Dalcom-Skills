---
name: prototype
description: 'Use when committing the wrong product answer would be expensive to unwind and a cheap sketch cannot settle how it should work, feel, or read. Not for visual probes during framing, deciding what to build, polishing a working feature, or shipping the real thing.'
---

# Prototype

Build a minimal throwaway artifact that a live human in the current session can see or drive to settle one concrete product fork before committing engineering effort. Halt immediately if headless/no human is present to experience it, or route away if a sketch suffices, the choice is already settled, or the ask is production polish/implementation.

## Question-matched fidelity, overlay restoration, and decision write-back

1. Confirm human presence, build authorization, exact product question, and judgment mode (`seeing` rendered layout/density/finish vs `driving` flow/state/control response), reading only directly touched repo files.
2. Default to an isolated standalone web artifact; overlay the existing app ONLY when testing in-context page density/chrome, recording every touched tracked file and restoring all overlay edits cleanly afterward (never committing overlays, never deleting kept standalone prototypes, and halting with dirty paths named if restoration fails).
3. Record settled user judgments and adjustments in a concise decisions note (writing back ONLY to a directly session-named plan/contract when the user applies the result; halting old work immediately if the user pivots the question), and return tested questions, settled choices, surviving prototype/note paths, and recommended next owner (`frame-product-idea` vs planning) without invoking it.
