---
name: ui-design
description: 'Use when starting UI work, defining palettes or tokens, fixing AI-generic UI, or persisting a design system to DESIGN.md (modes: implement, persist). Not for live URLs.'
---

# Design

Establish a committed visual direction before deriving tokens, and commit runtime-native tokens before writing UI code (`implement` mode, default: build token-backed UI passing the anti-slop audit; `persist` mode: preview token system + mockup/HTML and write `DESIGN.md` + `AGENTS.md`/`CLAUDE.md` pointers strictly after explicit user approval). Local project files only (VCS rollback).

## 1. Surface register, parallel direction contrast, and per-axis selection

1. Require target surface (`landing`, `dashboard`, `settings`, `docs`, `tool`, `TUI`, `CLI`, `desktop`) and concrete runtime (`CSS/HTML`, `React/Tailwind/shadcn`, `Bubble Tea/Ratatui/Textual`, `clap/cobra/cmdliner/typer`, `Tauri/Slint/egui/Iced`, `Qt/QML`; halt and ask if missing). Classify register (`brand` where design IS the product vs `product` where design serves the task), record primary user, density, motion budget (ms), and a 1-sentence physical/lighting scene forcing dark vs light mode, and load only needed references from `references/{web,react,tui,cli,desktop,qt,motion,diversity,paradigms,cjk,chinese,japanese,korean,design-systems,anti-slop,soul,personas,cognitive-load,interaction-design,ux-writing}.md`.
2. Explore `3-4` genuinely contrasting directions in parallel (re-dispatching if any two pass a headline-swap similarity check), each specifying `Name`, `Taste anchors`, `4-6 OKLCH swatches` (never default Tailwind/Material/Bootstrap ramps), `Display + text type pair` (`<=2` families unless mono code accent is required), `Spacing subset` from `4/8/12/16/24/32/48/64`, and `Motion` (`ms` + 1 easing curve; plus `Component primitives` and `Interaction states` in `persist` mode).
3. Resolve `direction`, `density`, `motion budget`, and `type pair` via separate single-select questions (`(Recommended)` first; never multi-select for single-axis defaults), pick color coverage (`Restrained <=10% accent` product default, `Committed 30-60%`, `Full palette 3-4 roles`, or `Drenched`), and emit all color/type/space/radius/shadow/motion tokens in the runtime's native token system before writing component code.

## 2. Cross-runtime invariants and anti-slop audit

Enforce on every surface: custom OKLCH tokens only (zero hardcoded hex or mid-build spacing/font drift), mixed-script + emoji/symbol rendering and input-preservation checks on multilingual surfaces, named-property transitions (`opacity`/`transform`, never `transition: all`), and semantic landmarks (`nav`, `main`, `article`) before utility classes.

Fail the audit and fix at the root on any AI-slop tell (purple-blue/pink gradients, standalone `Inter` or `system-ui`, centered-hero + 3-card grid preset, blanket glassmorphism, uniform `rounded-lg`/`shadow-md`, default `slate-500`/`blue-500`, colored card-border hierarchy, production emoji icons) or overkill tell (decorative pixel-filling, gradient-per-section, entrance animation on every node, clashing multi-paradigm mashups).
