---
name: ui-animation
description: 'Use when the user invokes /ui-animation to build spring, easing, gesture, and choreographed animations with correct physics and reduced-motion support. Not for auditing existing motion or finding animation opportunities.'
disable-model-invocation: true
---

# UI animation

Implement exactly one purposeful UI animation (`entrance`, `exit`, `state transition`, `scroll-linked`, `gesture-driven`, or `continuous ambient`) serving `feedback`, `transition`, `continuity`, or `guidance` inside the local project directory (VCS rollback; zero remote/network/auth calls; audit-only hunts and compound multi-animation asks are refused until split or clarified).

## Physics parameterization, inline code, and `prefers-reduced-motion`

1. Confirm project-local UI target and framework/library (stop and ask if framework cannot be inferred; reject purposeless motion; propose local Python curve-fitting extraction first when given a reference video, discarding partial outputs and reporting script + failure point on script error).
2. Parameterize every moving element explicitly with zero magic numbers: `Spring` (`mass`, `stiffness`, `damping`, settling threshold), `Easing/keyframes` (duration + `cubic-bezier`, defaulting `150-250ms` micro-interactions, `250-400ms` transitions), or `Gesture` (drag axis, snap points, release velocity), plus multi-element choreography (`sequence`, `stagger`, `overlap`).
3. Inline framework-native animation code annotated per target/parameter, substitute instant state flips or opacity-only fades under `prefers-reduced-motion` (documented explicitly), present for human visual confirmation (required for completion), and return per-element curves/springs, durations, reduced-motion flag, and any curve-fitting script output.
