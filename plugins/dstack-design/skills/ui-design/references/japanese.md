# japanese.md, JP locale production reference

Japanese product UI reference loaded via `cjk.md` (grounded 2026-08-26; drift layer snapshot 2026-04-29). Always set `lang="ja"` on root/JP nodes so OpenType `locl` selects JP shinjitai over PRC simplified glyphs (`直 / 骨 / 黄`).

## 1-2. Screen typography and JP font stack

Japanese uses no inter-word spaces:
- `line-break: auto` (modern SaaS default) or `strict` (JIS kinsoku forbidding `、。ーぁぃぅぇぉっゃゅょゎ` at line start and `「『（〈《〔` at line end; `loose` permits hanging small kana on narrow mobile).
- `word-break: normal` (`break-all` only if long Latin/number runs overflow; never Korean `keep-all` unless paired with BudouX `<wbr>`/ZWSP).
- `text-justify: auto` (`inter-word` is a no-op), native `<ruby><rt>` for furigana (parse Aozora `漢字《ふりがな》` into `<ruby>`), and `text-combine-upright: all` for tate-chu-yoko inside `writing-mode: vertical-rl` (reserve `vertical-rl` strictly for print-editorial/EPUB surfaces; web manga like Shueisha Jump TOON 2025 uses vertical-scroll horizontal Webtoon strips).

Fonts (Noto Sans JP shipped on Windows Update Apr 2025, ending the Yu Gothic/Meiryo gap; ~1.6 MB/cut un-subset so `unicode-range` subsetting is mandatory; test Hiragino `font-weight: 600` on both Chromium and Safari macOS):
- System-first stack (SmartHR/Mercari standard): `font-family: "Hiragino Sans", "Yu Gothic UI", "Noto Sans JP", system-ui, sans-serif;` (Hiragino Mincho ProN W3/W6 for serif).
- Open webfonts when brand voice requires: `Noto Sans JP` (9 weights), `LINE Seed JP` (5 weights, OFL 1.1), `IBM Plex Sans JP 3.0.0` (2025-09-10, 7 styles, 6,355 kanji, metric-matched to Plex Sans). Note: Söhne JP and Geist JP do NOT exist—claiming either is a slop tell.

## 4. BudouX phrase line-breaking

`@google/budoux` `0.11.0` (~15 KB ML phrase segmenter; Python/JS/Java; native in Chrome 119+; production-proven on Adobe.com): injects `<wbr>`/ZWSP phrase breaks paired with `word-break: keep-all` (`translateHTMLString` in `0.11.0+` applies it directly on block elements without outer `<span>` wrappers). Never use `kuromoji.js` (MeCab NLP tokenizer) or hardcoded `<br>` for line wrapping.

## 5-8. JP design systems, forms, studios, and 2025-2026 register

- Major JP design systems: `SmartHR` (fully open at `smarthr.design` + `kufu/smarthr-design-system`; cyan-teal `#00c4cc`, 4-step extended palettes Stone/Aqua/Sakura/Momiji/Marine/Galaxy/Earth, Yu Gothic system-font mandate), `Mercari DS 4.0` (Jun 2025 atomic rebuild banning polymorphic mega-components + Dec 2025 Server-Driven UI), `freee` (Vibes -> 2025 Standard UI + AI verifier "cutter"), `Cybozu` (kintone token+component weekly releases), `LINE LDS`, `Goodpatch Sparkle` (Jun 2025), `Money Forward`.
- Forms: largest-to-smallest address order (`郵便番号 -> 都道府県 -> 市区町村 -> 町名 -> 番地 -> 建物名`); postal autofill via `yubinbango.js` (`class="h-adr"`, `p-postal-code`/`p-region`/`p-locality`/`p-street-address`) or official Japan Post Digital Address API (May 2025, superseding `ken_all.csv` scraping); accept both zenkaku and hankaku on input and normalize on submit; validate Qualified Invoice Issuer IDs (`適格請求書発行事業者登録番号`) as `T` + 13 digits with visible help text.
- Studios & register: Goodpatch, Takram, Concent, PARTY, Nendo, Cinra. JP B2B SaaS favors high information density as transparency, neutral cyan/blue accents, and zero-webfont system stacks rather than Toss-style airy photography or sparse Western 3-card heroes.

## 9-10. JP anti-slop bans and citations

Bans: decorative sakura petals, washi textures, Hinomaru-red primary brand color (Mercari `#FF0211` is neutral-ground accent only), SC/wrong-locale fonts without `lang="ja"`, synthetic `font-style: italic` on CJK (use weight or `text-emphasis`), CJK `letter-spacing` (use OpenType `palt`/`halt`), `hyphens: auto`, and manual `<br>` wrapping.

Sources (verified 2026-04-29): `w3.org/TR/jlreq`, `w3c.github.io/i18n-drafts/articles/vertical-text`, `smarthr.design/basics/colors`, `engineering.mercari.com/en/blog/entry/20250624` & `20251214`, `corp.freee.co.jp/news/20231219_design.html`, `designsystem.line.me`, `github.com/google/budoux`, `github.com/yubinbango/yubinbango`, `seed.line.me`, `fonts.google.com/specimen/IBM+Plex+Sans+JP`, `klim.co.nz/fonts/soehne`, `aozora.gr.jp`, `zenn.dev/cybozu_frontend/articles/css-day-2025`, `goodpatch.com/blog/2025-12-reflection`, `labrid.jp/post-1140`, `ics.media/entry/200317`, `jeffreyfrancesco.org/weblog/2025022801`.
