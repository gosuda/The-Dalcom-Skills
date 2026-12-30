---
name: gui-testing
description: 'Use when testing a native desktop application window through AT-SPI2, AXUIElement or Windows UI Automation with real keyboard or pointer input and persisted-state checks. Not for browser or Electron pages: use browser-testing. Not for terminal interfaces: use tui-testing.'
---

# GUI testing

Exercise real native desktop windows on Linux, macOS, or Windows in the parent session (zero subagents), asserting persisted/served application state alongside visual screenshots when layout/theme/DPI claims apply. Route browser/Electron work to `browser-testing`, PTY terminals to `tui-testing`, one-off plain CLI runs to `tests-advanced` (`control-cli`), and multi-service journeys to `e2e`. Mark unavailable platform drivers or sandboxes `not run`.

## Platform drivers, sandbox pinning, and process-group cleanup

- Drivers (inspected 2026-12-18): Linux AT-SPI2 (`libatspi` 2.62.0.1, https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/: role/name, `AtspiAction`, `AtspiComponent`, `ATSPI_RELATION_LABELLED_BY`, 800ms default timeout, hardware-synthesizing `atspi_generate_keyboard_event` / `atspi_generate_mouse_event`); macOS `AXUIElement.h` (https://developer.apple.com/documentation/applicationservices/axuielement_h: `AXIsProcessTrusted()`, `AXUIElementCreateApplication`, `CopyAttributeValue`, `PerformAction`, `CopyElementAtPosition`, handling `kAXErrorAPIDisabled`/`CannotComplete`/`InvalidUIElement`); Windows UI Automation (https://learn.microsoft.com/en-us/windows/win32/winauto/entry-uiauto-win32: control type + name).
- Run untrusted/unpinned code strictly inside a credential-free, network-denied sandbox with a private virtual display (else static-only `not run`). Pin `LANG`/`LC_ALL`, light/dark toolkit theme, DPI/font scale, screen/window geometry, and disposable `HOME`/config/cache/data dirs.
- Locate controls by accessible role + name first (limiting recorded OCR/image matching strictly to custom canvas regions without a11y nodes). Distinguish hardware-synthesized real input into a mapped foreground window from direct `AtspiAction`/`AXUIElementPerformAction`/Invoke calls (labeling action-only checks explicitly and reporting real-input claims `not run` when synthesis is unavailable).
- Poll observable conditions with bounded deadlines (re-checking after the last settle read; zero fixed sleeps), verify real persisted file/DB/IPC/server state (using screenshots only for visual claims), and always terminate/verify the owned process group, helpers, virtual display, and disposable dirs in cleanup. Return per-scenario inputs, awaited conditions, state/visual evidence, platform/driver, verdict (`pass|fail|not run`), and cleanup status.
