---
name: practice-tauri
description: 'Use when writing, reviewing, or refactoring Tauri 2 desktop and mobile apps with a Rust backend and a web frontend. Not for browser-only frontends, Electron apps, or apps still on Tauri 1 that are not being migrated.'
---

# Tauri practice

Grounded against Tauri / Tauri CLI / `@tauri-apps/api` `2.13.0` (2026-12-12; Rust MSRV `1.92`..`1.94`). Read `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`, `src-tauri/capabilities/`, and `package.json` first—never raise pins or widen permissions unasked, and keep generated `src-tauri/gen/schemas` out of git. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-rust` for backend and `practice-typescript` for frontend; wire plugins via `tauri add <plugin>`.

## Picks for new code

- WebdriverIO + `@wdio/tauri-service` (`browser.tauri.execute()`); `tauri-plugin-{opener,store,updater}` (mandatory signature verification); `thiserror` `2.0.21` enum with manual `Serialize` at command boundaries (`invoke` rejects `anyhow`/unserializable errors; skip `tauri-specta` until stable 2.x ships); `tokio::fs` inside `async` commands; `tauri::ipc::Response` for raw bytes and `tauri::ipc::Channel` for streams.

## Tauri 2 -> 2.13 changes

| Stale | Current | Since |
|---|---|---|
| `tauri.allowlist` / broad `:default` grants; assuming `capabilities/*.json` are opt-in | Deny-first per-window/platform files in `src-tauri/capabilities/` (auto-enabled unless `app.security.capabilities` restricts them) + narrow `commands.allow` and `scope.{allow,deny}`; `app.security.*` & `app.windows.*` (`dragDropEnabled`) | 2.0 |
| `Window`/`get_window`; `@tauri-apps/api/{tauri,window,fs,dialog,http,shell,updater}`; `shell.open`; `emit_all`/`listen_global` | `WebviewWindow`/`get_webview_window`; `@tauri-apps/api/{core,webviewWindow}` + `@tauri-apps/plugin-*`; `tauri-plugin-opener` (`openPath`, `openUrl`, `revealItemInDir`; reserve `plugin-shell` for scoped sidecars); `emit`/`emit_to`/`emit_filter` + `listen_any` (always `await listen(...)` before storing unlisten handle) | 2.0 |
| `.env` `TAURI_PRIVATE_KEY`; `build.{devPath,distDir}`; Windows `https://tauri.localhost`; `iconAsTemplate`; `dataStoreIdentifier` | Shell-exported `TAURI_SIGNING_PRIVATE_KEY` (`_PASSWORD`); `devUrl`/`frontendDist`; `http://tauri.localhost` (or `useHttpsScheme`); `iconIsTemplate`/`set_icon_templated` & `profileIdentifier` (2.13) | 2.0 / 2.13 |
| Unregistered or `pub` root `#[tauri::command]`; positional args; blocking command IO; borrowed `&str` in `async` commands; bulk/secret event JSON; global statics; monolith `main.rs` | Private commands in `lib.rs` (or `pub` in submodules) registered with unique names in `generate_handler!`; camelCase arg object + `Result<T, SerializableError>`; `async` commands taking owned `String`/`State<T>` (`.manage(state)`, generic over `R: Runtime` for mock tests); `Response`/`Channel` over JSON events; `#[cfg_attr(mobile, tauri::mobile_entry_point)] pub fn run()` in `lib.rs` (enable `config-json5`/`config-toml` on both `tauri` & `tauri-build` if used) | 2.0 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-rust` gates in `src-tauri/`, `practice-typescript` gates in frontend root, mock-runtime/IPC tests (`references/testing.md`), and `timeout 900 pnpm tauri build`.

## References

Load `references/{practices,common-failures,security,concurrency,testing,versions-and-sources}.md` as needed.
