# desktop.md, native cross-platform desktop surfaces

Non-Electron native desktop reference across Tauri 2.x, Slint 1.19, egui 0.38, and Iced 0.14 (grounded 2026-12-22; Tauri mobile 2026-08-31). Pick by language fit and render model (retained vs immediate); post-minimalism, M3 Expressive, and Fluent 2 fit desktop shells while hardcoded single-OS colors (`#0078D4` painted on macOS/Linux) are banned.

## 1-5. Four desktop runtimes

- Tauri `2.13.1` (2.0 GA 2024-10-02; iOS/Android mobile GA Apr 2026; `<10 MB` binaries on OS webviews WebKit / WebView2 / WebKitGTK): web frontend reads OKLCH CSS tokens while Rust handles typed `#[tauri::command]` IPC (`invoke<string>('cmd', args)`), OS menus (`tauri::menu` / `muda` `MenuBuilder` + `CmdOrCtrl+O`), `tauri-plugin-dialog`, and `tauri-plugin-notification`. Keep 2.x per-command permissions/allowlists narrow (`fs:allow-read-text-file` scoped to one dir, never `fs:default`).
- Slint `1.19.1` (`<300 KiB` runtime; Rust/C++/Node bindings; compile-time validated `.slint` property graph):
  ```slint
  import { Button, VerticalBox } from "std-widgets.slint";
  global Theme { out property <color> accent: #d97757; out property <color> surface: #fafaf9; }
  export component MainWindow inherits Window {
      background: Theme.surface;
      VerticalBox { Button { text: "ready"; primary: true; } }
  }
  ```
- egui `0.38.1` (immediate-mode via `eframe` native/WASM or Bevy; zero retained scene graph): mutate cloned `ui.ctx().global_style()` via `set_global_style` (avoiding per-frame heap allocations on hot paths) and trigger external updates with `ui.ctx().request_repaint()`.
- Iced `0.14.x` (retained Elm `update`/`view`/`subscription` in Rust on `wgpu` with software fallback): `iced::run(App::update, App::view)` or `iced::application(new, update, view)` styled through token-backed `iced::theme::Theme`.

## 6-8. Native OS affordances, token lifecycle, and bans

- Always use native OS menus, file pickers, and notifications (`tauri::menu` + plugins; Slint native menu integrations; `rfd` + `notify-rust` + `winit` on egui/Iced)—custom HTML modals-as-menus or toy file pickers break platform muscle memory (custom palettes belong only in canvas/creative toolbars).
- Token updates: retained runtimes (Tauri CSS scope, Slint `global Theme`, Iced theme message) require an explicit trigger on runtime theme switch; immediate-mode `egui` re-reads `global_style()` every frame automatically.
- Bans: Electron for lightweight utilities (~10x RAM / ~5x cold-start penalty unless bundled Chromium/DevTools is strictly required), hardcoded OS accent hexes in components, and un-sandboxed filesystem permissions. Refs: `tauri.app`, `slint.dev`, `egui.rs`, `iced.rs`.
