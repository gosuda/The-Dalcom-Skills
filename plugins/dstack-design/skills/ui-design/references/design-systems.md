# Design systems reference

Grounded 2026-12-22 (DTCG, package versions) and 2026-08-31. Commit direction first (`references/paradigms.md`), then bind tokens + behavior in code.

## §1-§3. DTCG 2025.10, transition tokens, and Style Dictionary 5

DTCG Format Module reached Final Community Group Report on 2025-10-28 (`.tokens.json`, supported across Figma, Tokens Studio, Penpot, Style Dictionary `5.8.1`). Fields: `$type` (`color`, `dimension`, `typography`, `shadow`, `gradient`, `cubicBezier`, `duration`, `fontFamily`, `fontWeight`, `number`, `strokeStyle`, `transition`), `$value`, `$description`, and transitive `{group.name}` aliases (no cycles; never hand-edit generated outputs).

```json
{
  "color": { "brand": { "primary": { "$type": "color", "$value": "#5B5BD6" } } },
  "motion": {
    "ease-out-quart": { "$type": "cubicBezier", "$value": [0.25, 1, 0.5, 1] },
    "fast": { "$type": "duration", "$value": "120ms" },
    "no-delay": { "$type": "duration", "$value": "0ms" },
    "transition-fast": {
      "$type": "transition",
      "$value": { "duration": "{motion.fast}", "delay": "{motion.no-delay}", "timingFunction": "{motion.ease-out-quart}" }
    }
  }
}
```

Style Dictionary `5.8.1` supports `$type: "transition"` and async custom transforms natively; set `options: { outputReferences: true }` on `css/variables` so `{aliases}` compile to `var(--...)` for runtime theme switching (`css`, `ios-swift`, `android`, `compose`).

## §4. Radix Colors and color quality controls

Radix Colors (`@radix-ui/colors` `3.0.x`; Primitives unified under `radix-ui` `1.9.1`, WorkOS-maintained): 31 scales (6 gray, 25 chromatic) x 12 semantic steps (P3 + alpha variants; `blue` / `blueDark` swap cleanly): `1` app bg, `2` subtle bg, `3` UI bg, `4` hover UI, `5` active UI, `6` subtle border, `7` UI border, `8` hover border/focus ring, `9` solid fill, `10` solid hover, `11` muted text, `12` high-contrast text. Note: Radix uses APCA internally, but APCA was removed from WCAG 3 in July 2023—never claim APCA-WCAG-3 compliance.

- Contrast traps to reject: light-gray or yellow on white (sub-AA; placeholders still require `4.5:1`), neutral gray on colored grounds (tint toward ground hue instead), red/green pairs (~8% male deuteranopia/protanopia), vibrating blue-on-red, unbacked thin text over photos, and pervasive alpha workarounds (`bg-black/10` instead of dedicated `--surface-overlay-*` tokens; reserve alpha for focus rings, modal scrims, and intentional glass).
- Dark mode != inverted light mode: replace shadows with 3 lighter elevation steps (`oklch L 0.15 / 0.20 / 0.25` at constant brand hue/chroma; never pure `0` black), slightly desaturate glaring accents, and tune optical text weight/line-height per font.

## §5-§7. Production system exemplars

- Material 3 Expressive (`androidx.compose.material3` `1.5.0`, 2026-11-18; gate experimental widgets like `LoadingIndicator` with `@ExperimentalMaterial3ExpressiveApi`): HCT seed-derived tonal roles (`primary`/`onPrimary`, `primaryContainer`/`onPrimaryContainer`, `surface`/`surfaceVariant`/`surfaceContainer`, `outline`), emphasized motion, and expressive typography. Always override seed + tokens (shipping stock M3 defaults is a primary slop tell).
- Fluent 2 (`@fluentui/react-components` `9.75.3`): backplate-luminosity-aware shadows (diffuse low-alpha on light backplates; tight high-alpha `0.4..0.55` on dark backplates under one semantic elevation token) and Connected Animations preserving element identity across views.
- Apple HIG 2025-2026: visionOS physical 3D depth/gaze/pinch + Liquid Glass (shipped 2025-09-15 across iOS/iPadOS/macOS/watchOS/visionOS 26: content-responsive `.thinMaterial`/`.regularMaterial`/`.thickMaterial`, never indiscriminate `backdrop-filter: blur(20px)`).

## §8. Semantic two-layer naming, 13-state matrix, and font loading

- Two-layer tokens: map primitives (`--blue-500`) into role-named semantics (`--color-text-default`, `--space-section-y`, `--text-heading-lg`) so themes swap only the semantic layer.
- Mandatory 13-state component matrix: `default`, `hover`, `focus-visible` (`>=3:1` ring), `active`, `disabled`, `loading` (submit stays enabled until request fires), `error`, `success`, `empty` (copy + CTA), `overflow`, `long-text`, `short-text`, `first-run`.
- Type & loading: 5-step modular scale (`xs` 0.75rem, `sm` 0.875rem, `base` 1rem, `lg` 1.25-1.5rem, `xl+` 2-4rem; commit one `1.25`/`1.333`/`1.5` hierarchy ratio; fixed `rem` in app UIs, `clamp()` with `max <= 2.5 * min` only on marketing display; `0.05..0.12em` tracking on uppercase/small-caps; paragraph spacing OR indent, never both). Eliminate CLS font-swap shift with metric-overridden `@font-face` fallbacks (`size-adjust`, `ascent-override`, `descent-override`, `line-gap-override` via Fontaine), `font-display: swap` (or `optional` for zero-CLS ~100ms budget), single critical-weight preload, and variable fonts (`font-optical-sizing: auto`) when `>=3` weights are used.

Refs: `designtokens.org/TR/2025.10/format/`, `amzn.github.io/style-dictionary`, `radix-ui.com/colors`, `m3.material.io`, `fluent2.microsoft.design`, `developer.apple.com/design`.
