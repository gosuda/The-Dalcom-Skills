# cjk.md, cross-CJK direction-shaping ref

Cross-locale CJK rules for locale tagging, Pan-CJK font subsetting, typography, glyph unification, and anti-slop bans (grounded 2026-08-31). Fan out to `korean.md`, `japanese.md`, or `chinese.md` for single-locale depth.

## 1-5. BCP 47 locale tags, Source Han / Noto CJK 2.005, and platform fonts

Always set `lang` on `<html>` (`zh-Hans`, `zh-Hant` / `zh-Hant-HK` / `zh-Hant-TW`, `ja`, `ko`) and override mixed-locale children with `:lang(...)` so OpenType `locl` swaps regional glyphs at shared Han-unified codepoints (`骨` U+9AA8, `直` U+76F4, `黄` U+9EC4) alongside region-distinct codepoints (`边` U+8FB9 SC / `邊` U+908A TC / `辺` U+8FBA JP).

- Pan-CJK webfonts: `Noto Sans/Serif CJK` == `Source Han Sans/Serif` (`2.005`, 2025-06-18; SC/TC/HK/JP/KR across Unified CJK + Ext A-G; `wght 100..900` variable since 2021). Full static bundle is `~593 MB`, 5-locale variable OTC is `~32.9 MB`, and single-locale variable WOFF2 subset is `~4.1 MB`—always subset per locale; never ship full Pan-CJK over the wire (`Pretendard JP` scales kana/kanji 6.25% smaller to match Hangul).
- Non-redistributable system stacks: macOS/iOS (`PingFang SC/TC/HK`, `Hiragino Sans`, `Apple SD Gothic Neo`), Windows 11 (`Microsoft YaHei UI`, `Microsoft JhengHei UI`, `Yu Gothic UI`/`Meiryo`, `Malgun Gothic`), Android/Linux (`Noto Sans CJK SC/TC/JP/KR`).

## 6-8. Cross-CJK typography, IME check, and anti-slop summary

- Typography: body `line-height: 1.5..1.9` (`~+0.1em` over Latin), `letter-spacing: 0` (use OpenType `palt` for proportional horizontal metrics, `halt`/`hwid`/`fwid` for punctuation widths, `vpal`/`vert` for `vertical-rl`), and ZERO synthetic `font-style: italic` (use `text-emphasis` or weight).
- Mixed-script IME verification: compose and commit candidate CJK text alongside Latin in every input field, confirming single insertion without premature form submission.
- Cross-CJK anti-slop bans (`anti-slop.md §1.7`): CJK `letter-spacing`, synthetic italics, wrong-locale glyphs (JP build on SC copy), Tailwind/`system-ui` stacks lacking CJK fallbacks, `hyphens: auto`, `Pretendard` before `-apple-system`, plus cultural clichés (JP sakura/washi/Hinomaru-red; CN Lunar-New-Year red+gold/calligraphy body/ink-wash; KR K-pop pastel+serif/dancheong).

Specs: `w3.org/TR/{clreq,jlreq,klreq,css-writing-modes-3,css-text-3,css-ruby-1,css-text-decor-3}`, `w3.org/International/articles/language-tags`, `learn.microsoft.com/typography/opentype/spec/featurelist`.
