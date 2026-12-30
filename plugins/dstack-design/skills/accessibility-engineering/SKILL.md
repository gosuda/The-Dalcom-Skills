---
name: accessibility-engineering
description: 'Use when auditing an existing web interface for WCAG 2.2 AA conformance, triaging accessibility findings, or remediating keyboard, screen-reader, contrast, and focus violations. Not for building new components from scratch: use frontend-ui-engineering.'
---

# Accessibility engineering

Audit existing rendered web UIs for WCAG 2.2 AA conformance (W3C Recommendation 12 Dec 2024, checked 2026-12-18), triage verified DOM/a11y-tree defects by user impact, and remediate root causes in the local working tree (VCS rollback; zero network package installs, zero greenfield component builds, and headless CLIs/backends stay out of scope). Consult `references/accessibility-checklist.md` for semantic HTML, ARIA live regions, contrast rules, and anti-patterns.

## Live triage, three-dimension manual audit, and cold recheck

1. Run pre-installed local repo a11y checks (`command -v`) and verify every candidate against the live rendered DOM and accessibility tree (`Critical`: blocks access e.g. missing informative `alt`, empty buttons, unfocusable controls; `Serious`: contrast, unlabeled inputs, broken modal focus; `Moderate`: skipped headings, redundant ARIA; `Minor`: inner `lang` spans).
2. Audit manually across three axes (automated scans alone never prove WCAG 2.2 AA):
   - `Keyboard`: visual-order `Tab`, `Enter`/`Space` activation, `Escape` modal/popover close returning trigger focus, `Arrow` composite-widget navigation, zero focus traps.
   - `Screen reader`: test on a real browser+AT pair (VoiceOver/NVDA/Orca) for single `<h1>`, non-skipping headings, named landmarks, standalone link text, form labels/errors, and `aria-live` updates—or record `manual-untested` explicitly when no AT is available.
   - `Visual & pointer`: `>=4.5:1` normal text, `>=3:1` large text (`18pt`/`24px` or `14pt`/`18.67px` bold) and UI controls, 200% zoom without overlap/clipping, `forced-colors` + `prefers-reduced-motion`, SC 2.5.8 `24x24` CSS px pointer targets/spacing (`44x44` is AAA), and SC 2.4.7 Focus Visible kept distinct from SC 2.4.11 Focus Not Obscured (Minimum: fails only when sticky chrome completely hides focus; 2.4.13 is AAA).
3. Remediate root causes in priority order: (a) native semantic HTML first (`<button>`, `<a href>`, `<label for>`, `<dialog>`, `<select>`, `alt`/`alt=""`, `tabindex` `0`/`-1` only), then (b) minimal ARIA (`role`, `aria-label*`, `aria-describedby`, `aria-expanded`, `aria-live="polite|assertive"`) only where native HTML cannot express state.
4. Re-verify the rendered DOM, a11y tree, and local checks after every remediation via an isolated worker: For each independent review pass, dispatch a new read-only reviewer given only the artifact, rubric, and source paths; omit author rationale and prior verdicts, never fork or resume, and never self-review. Record `parent-turn: verified` or `parent-turn: unverified` and `host-instructions: excluded` or `host-instructions: leaked (<carrier>)`; retry once with a new read-only reviewer on invalid, empty, timed-out, or failed output, and record `not run` if the retry fails or no reviewer is available. Block conformance claims on `not run` or any remaining failing criterion.
