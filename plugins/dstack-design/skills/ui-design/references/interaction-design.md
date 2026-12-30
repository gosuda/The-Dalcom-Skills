# Interaction design

Cross-runtime interaction rules (grounded 2026-12-22; companion to `web.md`, `react.md`, `tui.md`, `desktop.md`, `motion.md`, and `anti-slop.md §1.6`).

## 1. Eight mandatory states and `:focus-visible`

Design all eight states for every control: `Default`, `Hover` (pointer-only), `Focus` (keyboard/programmatic—never conflate with hover), `Active` (pressed), `Disabled`, `Loading` (skeletons beat spinners; low-stakes optimistic UI rolls back on error, never optimistic on payments/destructive ops), `Error`, and `Success`.

Never strip `outline: none` without a `:focus-visible` replacement (`>=3:1` contrast, `2-3px` thick, offset outside the control):
`button:focus { outline: none; } button:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }`

## 2. Forms, undo-over-confirm, and modals

- Forms: visible `<label>` always (placeholders vanish and are never labels), validate on blur (except live password-strength meters), and place inline errors below inputs wired via `aria-describedby`.
- Destructive actions: prefer immediate UI removal + expiring undo toast over reflexive confirmation dialogs; reserve confirm modals strictly for irreversible/high-cost/bulk destructive actions.
- Modals (exhaust inline/progressive disclosure first per `anti-slop.md §1.6`): pair `<main inert>` with `<dialog id="d">` opened via `dialog.showModal()` (focus-trapped, Escape-dismissed; NEVER add the static `open` HTML attribute when using `showModal()`, or `showModal()` throws).

## 3. Popovers and overflow-safe dropdown positioning

Never put `position: absolute` dropdowns inside `overflow: hidden|auto` ancestors or scatter `z-index: 9999` (use semantic tiers `dropdown 100 -> sticky 200 -> backdrop 300 -> modal 400 -> toast 500 -> tooltip 600`, or native top-layer `popover`).

- Native Popover API (`<button popovertarget="m">` + `<div id="m" popover>`): supplies top-layer escape, outside-click light-dismiss, and focus return; you must still wire ARIA roles (`menu`/`menuitem` or `listbox`/`option`), `aria-haspopup`/`aria-expanded`, and arrow/Home/End/type-ahead keys.
- CSS Anchor Positioning (Newly 2026-12-08: Chrome/Edge 157+, Firefox 162+, Safari/iOS 27+; partial 125+/147+/26+): pair `popover` or `position: fixed` fallback with `@supports`:
  ```css
  .trigger { anchor-name: --menu-trigger; }
  .dropdown { position: fixed; margin-top: var(--space-4); }
  @supports (anchor-name: --menu-trigger) {
    .dropdown { position-anchor: --menu-trigger; position-area: block-end span-inline-end; }
    @position-try --flip-above { position-area: block-start span-inline-end; margin-bottom: var(--space-4); }
  }
  ```
- Framework fallback when `@supports` fails: portal/teleport (`createPortal(..., document.body)`, `<Teleport to="body">`) + `position: fixed` computed from `getBoundingClientRect()` on scroll/resize with viewport-edge flip checks.

## 4. Keyboard navigation, touch targets, and gestures

- Roving `tabindex`: inside composite groups (`tablist`, menus, radios), keep active item `tabindex="0"` and siblings `tabindex="-1"`, moving within via Arrow keys and exiting via Tab. Include focus-revealed skip links (`<a href="#main-content">`).
- Hit targets & gestures: target `44x44pt` (WCAG 2.2 AA floor `24x24 CSS px`). Never make hidden gestures (swipe-to-delete) the sole path—hint via edge peek/coach marks and always provide a visible menu/button action.
