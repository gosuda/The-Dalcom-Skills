# korean.md, Hangul, Pretendard, Toss, Daangn

Korean product UI reference loaded via `cjk.md` (grounded 2026-08-26; trends snapshot 2026-04-29). Unlike JP/CN, Hangul uses interword spaces with syllable blocks (`음절`) as atomic units.

## 1-2. Hangul CSS and Pretendard fallback order

```css
:lang(ko) {
  word-break: keep-all;   /* csswg-drafts#4285 default; break-all splits mid-word (slop) */
  line-height: 1.7;       /* 150-190% Morisawa Hangul band */
  letter-spacing: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Pretendard', 'Apple SD Gothic Neo', system-ui, sans-serif;
}
```

- `Pretendard v1.3.9` (2023-11-05, Kil Hyung-jin / Sandoll; 9 weights + variable `45..920`; Inter Latin + Source Han Sans Hangul + M PLUS 1p Kana; matched within 1% of Apple SD Gothic Neo and 2% thinner than Source Han Sans): ALWAYS place `-apple-system` BEFORE `'Pretendard'` so native Apple glyphs win on macOS/iOS. Variants: `Std` (Latin/Greek/Cyrillic), `JP` (6.25% smaller kana/kanji), `GOV` (KR public-sector standard since Apr 2024).

## 3-4. Toss Design System (TDS) and Daangn Seed Design

- Toss (TDS, restraint + high-trust fintech): dual-API (`Flat` pre-assembled + `Compound` flexible, Jan 2026); `Toss Blue #0064FF` (Pantone 2175 C) + `Toss Gray #202632` (Pantone 433 C); custom `Toss Product Sans` (NOT Pretendard) + open-source `Tossface` emoji; forward-navigating error copy; component-level reduced-motion (`동작 줄이기`); de-ethnified neutral-yellow persona art; senior-usability rules (Dec 2024, 7.3M 50+ users: explicit button chrome, no confusing sample-data loops or motion-only instructions, declarative non-interrogative copy, assume non-scrolling).
- Daangn (`github.com/daangn/seed-design`, Apache 2.0 Bun monorepo: `@seed-design/css 3.7.1`, `@seed-design/react 3.6.2` [2026-12-17], `rootage-artifacts`, `qvism-preset`, `react-headless`, `stackflow`, `figma`, `mcp`, `tailwind4-theme`, plus `seed-icon`/`karrot-ui-icon`): warm illustrated marketplace register, brand `#ff6600` (`$color.palette.carrot-600`; `$color.fg.brand` -> `carrot-600` light / `carrot-700` dark), and `Stackflow` mobile back-stack navigation.

## 5-9. Studios, 2025-2026 trends, anti-slop bans, and citations

- Studio anchors: Studio fnt, Ordinary People, everyday practice (KR brutalism), Shin Shin, Triangle Studio, Workroom, Sulki & Min (Specter Press), Ahn Graphics (`ag.co.kr`), Dinamo x Yoon Mingoo `Favorit Hangul`. Trends: DS-as-product, universal-first senior accessibility as growth, modular Hangul display experiments, muted Acubi quiet-cool editorial, and `yozm.wishket.com` AI-tooling discourse.
- KR anti-slop bans: `Pretendard` before `-apple-system`, `word-break: break-all` on Korean prose, K-pop pastel + serif Hangul clichés, and `단청` (dancheong) festival primaries (`cjk.md §8`, `anti-slop.md §1.7`).

Sources: `github.com/w3c/csswg-drafts/issues/4285`, `w3c.github.io/i18n-drafts/articles/typography/linebreak.en`, `github.com/orioncactus/pretendard`, `cactus.tistory.com/306`, `morisawa-usa.com/post/hangeul-typogarphy-guide`, `github.com/daangn/seed-design`, `github.com/toss/tossface`, `toss.tech/category/design` (`rethinking-design-system`, `tds-color-system-update`, `persona`, `senior-usability-research`, `toss-design-system-guide`, `introducing-toss-error-message-system`), `team.daangn.com/blog`, `letterformarchive.org/news/contemporary-design-of-south-korea`, `yozm.wishket.com/magazine`.
