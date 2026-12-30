# tui.md, terminal UI surfaces

Terminal UI reference across Go (Bubble Tea v2), Rust (Ratatui 0.30+), and Python (Textual 8.2), grounded 2026-12-22 (`references/cli.md` covers non-interactive CLIs). Post-minimalism and neo-brutalism fit terminal grids; glassmorphism and M3 elevation have no terminal analogue. Do not claim TUI screen-reader compliance unless verified against the target reader.

## 1-4. Runtime stacks

- Go — Charm v2 (stable 2026-02-23: `charm.land/bubbletea/v2` `v2.4.x`, `charm.land/lipgloss/v2` `v2.1.x`, `charm.land/bubbles/v2` `v2.2.x`; `github.com/charmbracelet/*` is legacy v1):
  - `View()` returns `tea.View`; ncurses-derived Cursed Renderer diffs frames `~10x` faster than v1.
  - `Style.Render(s)` emits full ANSI while writer helpers (`lipgloss.Println`/`Fprintln`) downsample to terminal capability; `AdaptiveColor` is replaced by `lipgloss.LightDark(isDark)`.
  - Query background once in `Init()` (`return tea.RequestBackgroundColor`), fold `tea.BackgroundColorMsg` (`m.isDark = msg.IsDark()`) into model state with precedence `--theme` flag > app env var > `BackgroundColorMsg` > safe default (since SSH/terminals may drop the query), and pass `isDark bool` into widget/style constructors.
- Rust — `ratatui` `0.30.2` (immediate-mode full-frame redraw; split into `ratatui-core`, `ratatui-widgets`, `ratatui-crossterm`; `WidgetRef` remains behind `unstable-widget-ref`): map startup-detected `ColorTier` once into `Color::Rgb` (truecolor), `Color::Indexed(u8)` (256), or named ANSI 16 (`Color::Magenta`) before `frame.render_widget(...)`.
- Python — `textual` `8.2.8` (`App` -> `Screen` -> `Widget`, `reactive[T]`, CSS-like `$primary`/`$surface` variables, terminal + Textual Web dual target at higher startup/frame cost).

## 5-6. Density anchors and cross-runtime token resolver

Anchors (`anti-slop.md §4`): `lazygit` (every pane interactive, persistent hotkey legend, muted borders), `helix` (chrome/mode shifts in statusline while buffer stays calm), `gitui` (muted baseline with truecolor saturation reserved strictly for diff hunks). Never paint separators or every glyph in saturated accents.

Centralize theme + capability resolution once at startup (`$COLORTERM` `truecolor|24bit` -> Tier 3; `$TERM` `*-256color` -> Tier 2; else Tier 1; non-empty `NO_COLOR` drops all color unless overridden by explicit `--theme`/`--no-color` per `cli.md §6`) using semantic Rosé Pine role names (`rose`, `love`, `gold`, `pine`, `foam`, `iris`, `muted`, `subtle`, `text`):

```go
type Tokens struct{ LightTrue, DarkTrue, Light256, Dark256, Light16, Dark16 lipgloss.Color }

func (t Tokens) Resolve(isDark bool, tier Tier, noColor bool) lipgloss.Color {
    if noColor { return lipgloss.NoColor{} }
    switch tier {
    case TierTrueColor: if isDark { return t.DarkTrue }; return t.LightTrue
    case TierIndexed:   if isDark { return t.Dark256  }; return t.Light256
    default:            if isDark { return t.Dark16   }; return t.Light16
    }
}
```

Never branch on `isDark` or color tier inside individual widgets. Refs: `charm.land/bubbletea/v2`, `github.com/ratatui/ratatui`, `textual.textualize.io`.
